#!/usr/bin/env python3
"""
By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

Post-processor for a completed VibeX generation wave (video, image, or audio):
1. Concurrently download media files from direct `output_url` (or copy from `local_path`)
2. Optionally query exact `chargedPoint` / `taskCostTime` / `consumeMoney` via RunningHub OpenAPI v2
3. Optionally upscale 720P video outputs to 1080P via RunningHub Topaz Video (`plus` 48G, `Iris [iris-3]`)

Security: Never hardcode API keys. Reads `RUNNINGHUB_API_KEY` env var or `--config <config.json>`.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import shutil
import sys
import time
from pathlib import Path

try:
    import requests
except ImportError:
    raise SystemExit("ERROR: `requests` is required. Install dependencies with:\n  pip install -r requirements.txt")

UPLOAD_URL = "https://www.runninghub.cn/openapi/v2/media/upload/binary"
QUERY_URL = "https://www.runninghub.cn/openapi/v2/query"
DEFAULT_TOPAZ_WEBAPP_ID = "2098790412247982081"
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}


def configure_stdout():
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def min_bytes_for_path(path: Path, override: int | None) -> int:
    if override is not None:
        return max(1, override)
    if path.suffix.lower() in VIDEO_EXTS:
        return 50_000
    return 512


def archive_if_exists(dst: Path, out_dir: Path):
    if dst.exists():
        bak_dir = out_dir / "_archive_prev"
        bak_dir.mkdir(parents=True, exist_ok=True)
        ts_ms = int(time.time() * 1000)
        shutil.move(str(dst), str(bak_dir / f"{dst.stem}_{ts_ms}{dst.suffix}"))


def load_api_key_and_topaz_cfg(config_path: Path | None) -> tuple[str | None, dict]:
    topaz_cfg = {
        "webapp_id": DEFAULT_TOPAZ_WEBAPP_ID,
        "width": 1920,
        "height": 1080,
        "model": "Iris [iris-3]",
        "instance_type": "plus",
    }
    api_key = os.environ.get("RUNNINGHUB_API_KEY", "").strip() or None
    if config_path is not None:
        if not config_path.exists():
            raise SystemExit(f"ERROR: Config file not found: {config_path}")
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


def download_file(url: str, dst: Path, out_dir: Path, min_bytes: int, retries: int = 3) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    last_err = None
    tmp = dst.with_suffix(dst.suffix + ".part")
    for attempt in range(1, retries + 1):
        try:
            with requests.get(url, timeout=180, stream=True) as r:
                r.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(chunk_size=256 * 1024):
                        if chunk:
                            f.write(chunk)
                size = tmp.stat().st_size
                if size < min_bytes:
                    raise RuntimeError(f"Downloaded file unexpectedly small: {size} bytes (< {min_bytes})")
                archive_if_exists(dst, out_dir)
                shutil.move(str(tmp), str(dst))
                return dst
        except Exception as e:
            last_err = e
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass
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
    remote_file = data.get("fileName") or data.get("download_url")
    if not remote_file:
        raise RuntimeError(f"Upload API returned empty file reference: {body}")
    return remote_file


def upscale_topaz_1080p(api_key: str, topaz_cfg: dict, src_mp4: Path, dst_1080p: Path, out_dir: Path) -> dict:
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

    transient_errors = 0
    while True:
        if time.time() - t0 > 900:
            raise TimeoutError(f"Topaz task {utid} timed out after 900s")
        try:
            qr = requests.post(
                QUERY_URL,
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={"taskId": utid},
                timeout=30,
            )
            qr.raise_for_status()
            body = qr.json()
            transient_errors = 0
        except Exception as e:
            transient_errors += 1
            if transient_errors >= 5:
                raise RuntimeError(f"Topaz poll for {utid} failed 5 consecutive times: {e}")
            time.sleep(min(15, 3 * transient_errors))
            continue

        status = (body.get("status") or "").upper()
        if status == "SUCCESS":
            results = body.get("results") or []
            out_url = results[0].get("url") if results and isinstance(results[0], dict) else None
            if not out_url:
                raise RuntimeError(f"Topaz task {utid} succeeded without output URL: {body}")
            download_file(out_url, dst_1080p, out_dir, min_bytes=50_000)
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
    min_bytes_override: int | None,
) -> dict:
    cid = str(item.get("id") or Path(item.get("output_filename") or "unknown").stem)
    item_status = str(item.get("status") or "SUCCESS").upper()
    if item_status not in ("SUCCESS", "COMPLETED", "DONE"):
        err_msg = item.get("error") or f"Upstream manifest status={item_status}"
        print(f"[SKIP {cid}] {err_msg}", flush=True)
        return {"id": cid, "status": "FAILED", "rhTaskId": item.get("rhTaskId"), "error": err_msg}

    out_name = item.get("output_filename")
    if not out_name:
        raise RuntimeError(f"Manifest item {cid} missing `output_filename`")
    dst = out_dir / out_name
    min_bytes = min_bytes_for_path(dst, min_bytes_override)

    local_src = item.get("local_path")
    if local_src and Path(local_src).exists() and Path(local_src).stat().st_size >= min_bytes:
        dst.parent.mkdir(parents=True, exist_ok=True)
        archive_if_exists(dst, out_dir)
        shutil.copy2(local_src, dst)
    else:
        url = (item.get("output_url") or "").strip()
        if not url:
            raise RuntimeError(f"Manifest item {cid} has neither valid `local_path` nor `output_url`")
        download_file(url, dst, out_dir, min_bytes=min_bytes)

    rec = {
        "id": cid,
        "status": "SUCCESS",
        "file": str(dst),
        "size_mb": round(dst.stat().st_size / 1048576, 2),
        "rhTaskId": item.get("rhTaskId"),
    }

    if do_query and api_key and item.get("rhTaskId"):
        rec["vibex_usage"] = query_task_usage(api_key, str(item["rhTaskId"]))
        pts = rec["vibex_usage"].get("chargedPoint")
        print(f"[OK {cid}] {dst.name} ({rec['size_mb']} MB) | chargedPoint={pts}", flush=True)
    else:
        print(f"[OK {cid}] {dst.name} ({rec['size_mb']} MB)", flush=True)

    if do_upscale:
        if dst.suffix.lower() not in VIDEO_EXTS:
            print(f"[WARN {cid}] Skipping --upscale-1080p for non-video file: {dst.name}", flush=True)
        else:
            if not api_key:
                raise RuntimeError("--upscale-1080p requires RUNNINGHUB_API_KEY env var or --config with api_key")
            stem = dst.stem.replace("_720p", "")
            dst_1080 = out_dir / f"{stem}_1080p.mp4"
            rec["upscale"] = upscale_topaz_1080p(api_key, topaz_cfg, dst, dst_1080, out_dir)
            print(
                f"[1080P {cid}] {dst_1080.name} ({rec['upscale']['size_1080p_mb']} MB) "
                f"elapsed={rec['upscale']['upscale_elapsed_s']}s money={rec['upscale']['upscale_money']}",
                flush=True,
            )

    return rec


def main():
    configure_stdout()
    parser = argparse.ArgumentParser(description="VibeX wave concurrent downloader, point reporter & 1080P upscaler")
    parser.add_argument("manifest", type=Path, help="Wave JSON array with id, output_filename, rhTaskId, output_url")
    parser.add_argument("--out-dir", type=Path, default=Path("./outputs"), help="Directory to save downloaded media")
    parser.add_argument("--config", type=Path, default=None, help="Optional local config.json (never commit to git!)")
    parser.add_argument("--query-points", action="store_true", help="Query exact chargedPoint via RunningHub OpenAPI v2")
    parser.add_argument("--upscale-1080p", action="store_true", help="Upscale downloaded video clips to 1080P via Topaz (plus 48G)")
    parser.add_argument("--min-bytes", type=int, default=None, help="Override minimum valid downloaded file size in bytes")
    parser.add_argument("--report-json", type=Path, default=None, help="Optional path to save the full wave result JSON")
    parser.add_argument("--workers", type=int, default=5, help="Concurrent worker threads")
    args = parser.parse_args()

    if not args.manifest.exists():
        raise SystemExit(f"ERROR: Manifest file not found: {args.manifest}")
    items = json.loads(args.manifest.read_text(encoding="utf-8"))
    if not isinstance(items, list):
        raise SystemExit("ERROR: Manifest JSON root must be an array of task objects.")

    api_key, topaz_cfg = load_api_key_and_topaz_cfg(args.config)
    if (args.query_points or args.upscale_1080p) and not api_key:
        raise SystemExit("ERROR: Provide RUNNINGHUB_API_KEY environment variable or --config with a valid api_key.")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    results: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(args.workers, max(1, len(items)))) as ex:
        fut_map = {
            ex.submit(
                process_one,
                it,
                args.out_dir,
                api_key,
                topaz_cfg,
                args.query_points,
                args.upscale_1080p,
                args.min_bytes,
            ): it
            for it in items
        }
        for fut in concurrent.futures.as_completed(fut_map):
            it = fut_map[fut]
            try:
                results.append(fut.result())
            except Exception as e:
                cid = str(it.get("id") or it.get("output_filename") or "unknown")
                print(f"[FAIL {cid}] {e}", flush=True)
                results.append({"id": cid, "status": "FAILED", "rhTaskId": it.get("rhTaskId"), "error": str(e)})

    results.sort(key=lambda r: str(r.get("id") or ""))

    # Deduplicate by rhTaskId when multi-output jobs share one task ID
    seen_task_ids: set[str] = set()
    total_pts = 0.0
    for r in results:
        usage = r.get("vibex_usage") or {}
        tid = str(usage.get("taskId") or r.get("rhTaskId") or "")
        pts_raw = usage.get("chargedPoint")
        if pts_raw is not None and (not tid or tid not in seen_task_ids):
            if tid:
                seen_task_ids.add(tid)
            try:
                total_pts += float(pts_raw)
            except (TypeError, ValueError):
                pass

    total_up_money = sum(float((r.get("upscale") or {}).get("upscale_money") or 0) for r in results)
    ok_count = sum(1 for r in results if r.get("status") == "SUCCESS")
    fail_count = len(results) - ok_count

    print("\n=== WAVE POST-PROCESS SUMMARY ===")
    print(f"Succeeded: {ok_count}/{len(results)} | Failed: {fail_count}")
    if args.query_points:
        pts_str = f"{int(total_pts)}" if total_pts.is_integer() else f"{total_pts:.2f}"
        print(f"Total VibeX Points (unique rhTaskId): {pts_str}")
    if args.upscale_1080p:
        print(f"Total Topaz 1080P Cost: ¥{total_up_money:.3f}")
    summary_text = json.dumps(results, ensure_ascii=False, indent=2)
    print(summary_text)

    if args.report_json:
        args.report_json.parent.mkdir(parents=True, exist_ok=True)
        args.report_json.write_text(summary_text + "\n", encoding="utf-8")

    if fail_count > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
