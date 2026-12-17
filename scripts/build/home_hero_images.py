from __future__ import annotations

from pathlib import Path


HERO_IMAGES_DIR = Path("docs/assets/images/Centresinria")
SUPPORTED_EXTENSIONS = {".avif", ".gif", ".jpeg", ".jpg", ".png", ".webp"}
FALLBACK_IMAGES = (
    "assets/images/1007721 (1).png",
    "assets/images/Centre-Inria-de-Paris_0.jpg",
    "assets/images/G_centre-inria-universite-lorraine_Facade-3-Inria-0239-438_1080x608.png",
)


def collect_home_hero_images(repository: Path) -> list[str]:
    directory = repository / HERO_IMAGES_DIR
    images = [
        path.relative_to(repository / "docs").as_posix()
        for path in directory.rglob("*")
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    ] if directory.exists() else []

    return sorted(images, key=str.casefold) or list(FALLBACK_IMAGES)


def on_env(env, config, files, **kwargs):
    repository = Path(config.config_file_path).resolve().parent
    env.globals["home_hero_images"] = collect_home_hero_images(repository)
    return env
