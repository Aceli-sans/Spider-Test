from pathlib import Path
from typing import Optional

BROWSER_PROFILE_DIR = "browser_profile"
COOKIE_FILE = "session.pkl"


def _find_login_info() -> Path:
    for name in ("login_info",):
        candidate = Path.cwd() / name
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(
        "找不到 login_info 配置文件\n请确保项目根目录有 login_info 文件\n"
        "可复制 login_info.example 并填写内容"
    )


def load_login_info(path: Optional[Path] = None) -> dict:
    config_path = path or _find_login_info()
    lines = [
        line.strip()
        for line in config_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if len(lines) < 4:
        raise ValueError(f"login_info 至少需要 4 行，当前只有 {len(lines)} 行")
    return {
        "username": lines[0],
        "password": lines[1],
        "sender_email": lines[2],
        "auth_code": lines[3],
        "to_email": lines[4] if len(lines) >= 5 else lines[2],
    }


def get_profile_dir() -> Path:
    return Path.cwd() / BROWSER_PROFILE_DIR


def get_cookie_path() -> Path:
    return Path.cwd() / COOKIE_FILE
