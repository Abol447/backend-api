import logging
import os
import re
import secrets
import shutil
import subprocess
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# مسیرها نسبت به پوشه‌ای هستن که uvicorn ازش اجرا می‌شه (ریشه‌ی پروژه).
# برای اطمینان توی .env مسیر مطلق بذار.
KEYS_DIR = Path(os.getenv("KEYS_DIR", "storage/keys"))
VIDEOS_DIR = Path(os.getenv("VIDEOS_DIR", "storage/videos"))

# آدرس عمومی API: داخل m3u8 نوشته می‌شه تا پلیر بدونه کلید رو از کجا بگیره
PUBLIC_API_URL = os.getenv("PUBLIC_API_URL", "http://localhost:8000").rstrip("/")

# حداکثر زمان مجاز برای یک ویدیو (ثانیه)
FFMPEG_TIMEOUT = int(os.getenv("FFMPEG_TIMEOUT", "7200"))

VIDEO_ID_RE = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")


def encrypt_video(input_path: str, video_id: str) -> None:
    """ویدیو رو به HLS رمزشده (AES-128) تبدیل می‌کنه."""
    if not VIDEO_ID_RE.match(video_id):
        raise ValueError("Invalid video_id")
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("ffmpeg نصب نیست (sudo apt install ffmpeg)")
    if not Path(input_path).is_file():
        raise FileNotFoundError(input_path)

    out_dir = VIDEOS_DIR / video_id
    KEYS_DIR.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    key_file = KEYS_DIR / f"{video_id}.key"
    if key_file.exists():
        # جلوگیری از بازنویسی کلید یه ویدیوی موجود (ویدیو رو خراب می‌کنه)
        raise FileExistsError(f"key already exists for {video_id}")
    key_file.write_bytes(secrets.token_bytes(16))

    key_info = KEYS_DIR / f"{video_id}.keyinfo"
    key_info.write_text(
        f"{PUBLIC_API_URL}/api/videos/{video_id}/key\n" f"{key_file.resolve()}\n"
    )

    cmd = [
        "ffmpeg",
        "-y",
        "-protocol_whitelist",
        "file",  # ورودی فقط از فایل محلی، نه شبکه
        "-i",
        str(Path(input_path).resolve()),
        "-c:v",
        "libx264",
        "-c:a",
        "aac",
        "-hls_time",
        "6",
        "-hls_playlist_type",
        "vod",
        "-hls_key_info_file",
        str(key_info.resolve()),
        "-hls_segment_filename",
        str(out_dir.resolve() / "seg_%03d.ts"),
        str(out_dir.resolve() / "index.m3u8"),
    ]
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=FFMPEG_TIMEOUT
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"ffmpeg timeout بعد از {FFMPEG_TIMEOUT} ثانیه")
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {result.stderr[-1500:]}")

    logger.info("video encrypted video_id=%s", video_id)
