import os
from urllib.parse import urlencode

from dotenv import load_dotenv
import qrcode
import streamlit as st

load_dotenv()

QR_DIR = os.getenv("QR_OUTPUT_DIR", "qrcodes")
DEFAULT_APP_URL = "https://laptop-manager-demo-assets-bylch.streamlit.app"


def get_app_base_url() -> str:
    try:
        if "APP_BASE_URL" in st.secrets and str(st.secrets["APP_BASE_URL"]).strip():
            return str(st.secrets["APP_BASE_URL"]).strip().rstrip("/")
    except Exception:
        pass
    url = os.getenv("APP_BASE_URL", DEFAULT_APP_URL).strip()
    return (url or DEFAULT_APP_URL).rstrip("/")


def build_asset_url(
    asset_tag: str,
    action: str | None = None,
    receipt: str | None = None,
) -> str:
    params: dict[str, str] = {"asset": asset_tag.strip()}
    if action:
        params["action"] = action.strip().lower()
    if receipt:
        params["receipt"] = receipt.strip()
    return f"{get_app_base_url()}/?{urlencode(params)}"


def generate_asset_qr(asset_tag: str, action: str | None = None) -> str:
    os.makedirs(QR_DIR, exist_ok=True)
    safe_tag = asset_tag.strip().replace("/", "_").replace("\\", "_")
    file_path = os.path.join(QR_DIR, f"{safe_tag}.png")

    payload = build_asset_url(asset_tag, action=action)

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(payload)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    img.save(file_path)
    return file_path
