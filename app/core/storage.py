from app.service.storage.local_storage import LocalStorage

private_storage = LocalStorage(
    base_path="storage/raw_videos",
    base_url="/private",
    allowed_ext={"mp4", "mov", "mkv"},
    max_size_mb=2000,
)
