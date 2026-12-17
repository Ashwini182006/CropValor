"""Shared CropValor brand assets used by Streamlit pages."""

from base64 import b64encode
from pathlib import Path


ASSETS_DIR = Path(__file__).resolve().parent / "assets"
PAGE_ICON = str(ASSETS_DIR / "cropvalor_favicon.svg")
ICON_PATH = ASSETS_DIR / "cropvalor_icon.svg"
LOGO_PATH = ASSETS_DIR / "cropvalor_logo.svg"


def _svg_data_uri(path: Path) -> str:
    encoded = b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


ICON_DATA_URI = _svg_data_uri(ICON_PATH)
LOGO_DATA_URI = _svg_data_uri(LOGO_PATH)
