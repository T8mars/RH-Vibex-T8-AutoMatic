#!/usr/bin/env python3
"""
By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

Post-processor for a completed VibeX generation wave:
1. Concurrently download MP4 files from direct `output_url` (or copy from `local_path`)
2. Optionally query exact `chargedPoint` / `taskCostTime` / `consumeMoney` via RunningHub OpenAPI v2
3. Optionally upscale 720P outputs to 1080P via RunningHub Topaz Video (`plus` 48G, `Iris [iris-3]`)

Security: Never hardcode API keys. Reads `RUNNINGHUB_API_KEY` env var or `--config <config.json>`.
"""

import argparse
import concurrent.futures
import json
import os
import shutil
import time
from pathlib import Path
import requests

UPLOAD_URL = "https://www.runninghub.cn/openapi/v2/media/upload/binary"
QUERY_URL = "https://www.runninghub.cn/openapi/v2/query"
DEFAULT_TOPAZ_WEBAPP_ID = "2098790412247982081"


def load_api_key_and_topaz_cfg(config_path: Path | None) -> tuple[str | None, dict]:
    topaz_cfg = {
        "webapp_id": DEFAULT_TOPAZ_WEBAPP_ID,
        "width": 1920,
        "height": 1080,
        "model": "Iris [iris-3]",
        "instance_type": "plus",
    }
    api_key = os.environ.get("RUNNINGHUB_API_KEY", "").strip() or None
    if config_path and config_path.exists():
        cfg = json.loads(config_path.read_text(encoding="utf-8"))
        if not api_key:
            k = (cfg.get("api_key") or "").strip()
            if k and not k.startswith("YOUR_"):
                api_key = k
        up = cfg.get("upscale_1080p") or (cfg.get("apps") or {}).get("upscale_1080p") or {}
        if up.get("webapp_id"):
            topaz_cfg["webapp_id"] = str(up["webapp_id"])
        if up.get("width") or up.get("default_width"):
            topaz_cfg["width"] = int(up.get("width") or up.get("default_width"))
        if up.get("height") or up.get("default_height"):
            topaz_cfg["height"] = int(up.get("height") or up.get("default_height"))
        if up.get("model") or up.get("default_model"):
            topaz_cfg["model"] = str(up.get("model") or up.get("default_model"))
        if up.get("instance_type") or up.get("default_instance_type"):
            topaz_cfg["instance_type"] = str(up.get("instance_type") or up.get("default_instance_type"))
    return api_key, topaz_cfg


def download_file(url: str, dst: Path, retries: int = 3) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            with requests.get(url, timeout=180, stream=True) as r:
                r.raise_for_status()
                tmp = dst.with_suffix(dst.suffix + ".part")
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(chunk_size=256 * 1024):
                        if chunk:
                            f.write(chunk)
                if tmp.stat().st_size < 50_000:
                    raise RuntimeError(f"Downloaded file unexpectedly small: {tmp.stat().st_size} bytes")
                shutil.move(str(tmp), str(dst))
                return dst
        except Exception as e:
            last_err = e
            if attempt < retries:
                time.sleep(2 * attempt)
    raise RuntimeError(f"Failed downloading {url}: {last_err}")


def query_task_usage(api_key: str, task_id: str) -> dict:
    r = requests.post(
        QUERY_URL,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={"taskId": task_id},
        timeout=30,
    )
    r.raise_for_status()
    usage = r.json().get("usage") or {}
    return {
        "taskId": task_id,
        "chargedPoint": usage.get("chargedPoint"),
        "taskCostTime": usage.get("taskCostTime"),
        "consumeMoney": usage.get("consumeMoney"),
        "settleMode": usage.get("settleMode"),
    }


def upload_media(api_key: str, file_path: Path) -> str:
    with open(file_path, "rb") as fh:
        resp = requests.post(
            UPLOAD_URL,
            headers={"Authorization": f"Bearer {api_key}"},
            files={"file": (file_path.name, fh)},
            timeout=300,
        )
    resp.raise_for_status()
    body = resp.json()
    if body.get("code") != 0:
        raise RuntimeError(f"Upload API error: {body}")
    data = body.get("data") or {}
    return data.get("fileName") or data.get("download_url")


def upscale_topaz_1080p(api_key: str, topaz_cfg: dict, src_mp4: Path, dst_1080p: Path) -> dict:
    t0 = time.time()
    remote_file = upload_media(api_key, src_mp4)
    nodes = [
        {"nodeId": "2", "fieldName": "file", "fieldValue": remote_file, "description": "file"},
        {"nodeId": "4", "fieldName": "value", "fieldValue": str(topaz_cfg["width"]), "description": "宽度"},
        {"nodeId": "5", "fieldName": "value", "fieldValue": str(topaz_cfg["height"]), "description": "高度"},
        {"nodeId": "6", "fieldName": "模型", "fieldValue": topaz_cfg["model"], "description": "模型"},
    ]
    sub = requests.post(
        f"https://www.runninghub.cn/openapi/v2/run/ai-app/{topaz_cfg['webapp_id']}",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={
            "nodeInfoList": nodes,
            "instanceType": topaz_cfg["instance_type"],
            "usePersonalQueue": "false",
        },
        timeout=60,
    )
    sub.raise_for_status()
    utid = sub.json().get("taskId")
    if not utid:
        raise RuntimeError(f"Topaz submit returned no taskId: {sub.text}")

    while True:
        if time.time() - t0 > 900:
            raise TimeoutError(f"Topaz task {utid} timed out after 900s")
        qr = requests.post(
            QUERY_URL,
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"taskId": utid},
            timeout=30,
        )
        qr.raise_for_status()
        body = qr.json()
        status = (body.get("status") or "").upper()
        if status == "SUCCESS":
            out_url = (body.get("results") or [{}])[0].get("url")
            download_file(out_url, dst_1080p)
            usage = body.get("usage") or {}
            return {
                "upscale_task_id": utid,
                "upscale_elapsed_s": round(time.time() - t0, 1),
                "upscale_money": usage.get("consumeMoney"),
                "file_1080p": str(dst_1080p),
                "size_1080p_mb": round(dst_1080p.stat().st_size / 1048576, 2),
            }
        if status in ("FAILED", "ERROR", "CANCELLED"):
            raise RuntimeError(f"Topaz task {utid} failed: {body}")
        time.sleep(5)


def process_one(
    item: dict,
    out_dir: Path,
    api_key: str | None,
    topaz_cfg: dict,
    do_query: bool,
    do_upscale: bool,
) -> dict:
    cid = item.get("id") or Path(item["output_filename"]).stem
    out_name = item["output_filename"]
    dst = out_dir / out_name

    # Archive existing target safely instead of silent loss
    if dst.exists():
        bak_dir = out_dir / "_archive_prev"
        bak_dir.mkdir(parents=True, exist_ok=True)
        shutil.move(str(dst), str(bak_dir / f"{dst.stem}_{int(time.time())}{dst.suffix}"))

    local_src = item.get("local_path")
    if local_src and Path(local_src).exists() and Path(local_src).stat().st_size > 50_000:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(local_src, dst)
    else:
        download_file(item["output_url"], dst)

    rec = {
        "id": cid,
        "file": str(dst),
        "size_mb": round(dst.stat().st_size / 1048576, 2),
        "rhTaskId": item.get("rhTaskId"),
    }

    if do_query and api_key and item.get("rhTaskId"):
        rec["vibex_usage"] = query_task_usage(api_key, item["rhTaskId"])
        pts = rec["vibex_usage"].get("chargedPoint")
        print(f"[OK {cid}] {dst.name} ({rec['size_mb']} MB) | chargedPoint={pts}", flush=True)
    else:
        print(f"[OK {cid}] {dst.name} ({rec['size_mb']} MB)", flush=True)

    if do_upscale:
        if not api_key:
            raise RuntimeError("--upscale-1080p requires RUNNINGHUB_API_KEY env var or --config with api_key")
        stem = dst.stem.replace("_720p", "")
        dst_1080 = out_dir / f"{stem}_1080p.mp4"
        rec["upscale"] = upscale_topaz_1080p(api_key, topaz_cfg, dst, dst_1080)
        print(
            f"[1080P {cid}] {dst_1080.name} ({rec['upscale']['size_1080p_mb']} MB) "
            f"elapsed={rec['upscale']['upscale_elapsed_s']}s money={rec['upscale']['upscale_money']}",
            flush=True,
        )

    return rec


def main():
    parser = argparse.ArgumentParser(description="VibeX wave concurrent downloader, point reporter & 1080P upscaler")
    parser.add_argument("manifest", type=Path, help="Wave JSON array with id, output_filename, rhTaskId, output_url")
    parser.add_argument("--out-dir", type=Path, default=Path("./outputs"), help="Directory to save downloaded MP4s")
    parser.add_argument("--config", type=Path, default=None, help="Optional local config.json (never commit to git!)")
    parser.add_argument("--query-points", action="store_true", help="Query exact chargedPoint via RunningHub OpenAPI v2")
    parser.add_argument("--upscale-1080p", action="store_true", help="Upscale downloaded clips to 1080P via Topaz (plus 48G)")
    parser.add_argument("--workers", type=int, default=5, help="Concurrent worker threads")
    args = parser.parse_args()

    items = json.loads(args.manifest.read_text(encoding="utf-8"))
    api_key, topaz_cfg = load_api_key_and_topaz_cfg(args.config)
    if (args.query_points or args.upscale_1080p) and not api_key:
        raise SystemExit("ERROR: Provide RUNNINGHUB_API_KEY environment variable or --config with a valid api_key.")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(args.workers, max(1, len(items)))) as ex:
        futs = [
            ex.submit(process_one, it, args.out_dir, api_key, topaz_cfg, args.query_points, args.upscale_1080p)
            for it in items
        ]
        for fut in concurrent.futures.as_completed(futs):
            results.append(fut.result())

    results.sort(key=lambda r: r["id"])
    total_pts = sum(int((r.get("vibex_usage") or {}).get("chargedPoint") or 0) for r in results)
    total_up_money = sum(float((r.get("upscale") or {}).get("upscale_money") or 0) for r in results)

    print("\n=== WAVE POST-PROCESS SUMMARY ===")
    if args.query_points:
        print(f"Total VibeX Points: {total_pts}")
    if args.upscale_1080p:
        print(f"Total Topaz 1080P Cost: ¥{total_up_money:.3f}")
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
