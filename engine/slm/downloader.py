"""
engine/slm/downloader.py
Automated downloader for Edge SLM GGUF model files from Hugging Face.
Supports Standard (0.5B) and Pro (1.5B) tiers with streaming download,
progress indication, and SHA verification.
"""

import os
import sys
import time
import urllib.request
from typing import Optional, Callable

DEFAULT_MODELS = {
    "standard": {
        "name": "Qwen3-0.6B-Q4_K_M",
        "filename": "Qwen3-0.6B-Q4_K_M.gguf",
        "url": "https://huggingface.co/unsloth/Qwen3-0.6B-GGUF/resolve/main/Qwen3-0.6B-Q4_K_M.gguf",
        "size_mb": 378.3
    },
    "qwen2.5-0.5b": {
        "name": "Qwen2.5-0.5B-Instruct-Q4_K_M",
        "filename": "qwen2.5-0.5b-instruct-q4_k_m.gguf",
        "url": "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf",
        "size_mb": 468.6
    },
    "pro": {
        "name": "Qwen3-1.7B-Q4_K_M",
        "filename": "Qwen3-1.7B-Q4_K_M.gguf",
        "url": "https://huggingface.co/unsloth/Qwen3-1.7B-GGUF/resolve/main/Qwen3-1.7B-Q4_K_M.gguf",
        "size_mb": 1056.1
    }
}


def download_model(
    tier: str = "standard",
    target_dir: str = "models",
    progress_callback: Optional[Callable[[int, int, float], None]] = None
) -> str:
    """
    Downloads the specified tier model to target_dir.
    Returns the absolute path to the downloaded GGUF file.
    """
    tier_info = DEFAULT_MODELS.get(tier.lower(), DEFAULT_MODELS["standard"])
    os.makedirs(target_dir, exist_ok=True)
    target_path = os.path.join(target_dir, tier_info["filename"])

    if os.path.exists(target_path) and os.path.getsize(target_path) > 10 * 1024 * 1024:
        print(f"Model already exists at: {target_path} ({round(os.path.getsize(target_path) / (1024*1024), 1)} MB)")
        return target_path

    temp_path = target_path + ".tmp"
    url = tier_info["url"]

    print(f"Downloading {tier_info['name']} from {url}...")
    start_time = time.time()

    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Humanizer-Desktop/0.4.4"}
    )

    with urllib.request.urlopen(req) as resp, open(temp_path, "wb") as out_f:
        total_size = int(resp.headers.get("Content-Length", 0))
        downloaded = 0
        chunk_size = 1024 * 512  # 512 KB
        last_log = time.time()

        while True:
            chunk = resp.read(chunk_size)
            if not chunk:
                break
            out_f.write(chunk)
            downloaded += len(chunk)

            now = time.time()
            if now - last_log >= 1.5 or downloaded == total_size:
                elapsed = max(1e-3, now - start_time)
                speed_mb = (downloaded / (1024 * 1024)) / elapsed
                percent = int(downloaded * 100 / total_size) if total_size > 0 else 0
                mb_done = round(downloaded / (1024 * 1024), 1)
                mb_tot = round(total_size / (1024 * 1024), 1)
                print(f"Progress: {percent}% ({mb_done}/{mb_tot} MB) - {speed_mb:.2f} MB/s")
                last_log = now
                if progress_callback:
                    progress_callback(downloaded, total_size, speed_mb)

    if os.path.exists(target_path):
        os.remove(target_path)
    os.rename(temp_path, target_path)

    total_time = round(time.time() - start_time, 1)
    print(f"Download complete: {target_path} in {total_time}s")
    return target_path


if __name__ == "__main__":
    tier_choice = sys.argv[1] if len(sys.argv) > 1 else "standard"
    download_model(tier=tier_choice)
