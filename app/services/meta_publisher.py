import json
import mimetypes
import os
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

GRAPH_API_VERSION = "v21.0"


def _build_multipart(fields: Dict[str, str], file_field: str, file_path: Path) -> tuple[bytes, str]:
    boundary = f"----ArquemBoundary{uuid.uuid4().hex}"
    chunks = []
    for k, v in fields.items():
        chunks.append(f"--{boundary}\r\n".encode("utf-8"))
        chunks.append(f'Content-Disposition: form-data; name="{k}"\r\n\r\n'.encode("utf-8"))
        chunks.append(str(v).encode("utf-8"))
        chunks.append(b"\r\n")

    mime_type = mimetypes.guess_type(str(file_path))[0] or "application/octet-stream"
    chunks.append(f"--{boundary}\r\n".encode("utf-8"))
    chunks.append(
        f'Content-Disposition: form-data; name="{file_field}"; filename="{file_path.name}"\r\n'.encode("utf-8")
    )
    chunks.append(f"Content-Type: {mime_type}\r\n\r\n".encode("utf-8"))
    chunks.append(file_path.read_bytes())
    chunks.append(b"\r\n")
    chunks.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(chunks), f"multipart/form-data; boundary={boundary}"


def resolve_facebook_credentials(system_config: Optional[Dict[str, str]] = None) -> tuple[str, str]:
    cfg = system_config or {}
    page_id = (os.getenv("FACEBOOK_PAGE_ID") or cfg.get("facebook_page_id") or "").strip()
    token = (os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN") or cfg.get("facebook_page_access_token") or "").strip()
    return page_id, token


def publish_to_facebook_page(
    post: Dict[str, Any],
    page_id: str,
    access_token: str,
    static_dir: str,
) -> Dict[str, Any]:
    """Publica texto + imagen binaria (si existe) directamente en una Página de Facebook vía Graph API."""
    if not page_id or not access_token:
        raise ValueError(
            "Faltan credenciales de Meta: configure FACEBOOK_PAGE_ID y FACEBOOK_PAGE_ACCESS_TOKEN en .env."
        )

    caption = (post.get("base_content") or post.get("title") or "").strip()
    if not caption:
        raise ValueError("La publicación no tiene texto/copy para enviar a Facebook.")

    media_urls = post.get("media_urls") or []
    if isinstance(media_urls, str):
        try:
            media_urls = json.loads(media_urls)
        except Exception:
            media_urls = []

    image_path: Optional[Path] = None
    if media_urls:
        rel = str(media_urls[0]).lstrip("/")
        candidate = Path(static_dir) / rel
        if candidate.exists() and candidate.is_file():
            image_path = candidate

    try:
        if image_path:
            url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{page_id}/photos"
            body, content_type = _build_multipart(
                {"caption": caption, "access_token": access_token},
                "source",
                image_path,
            )
            req = urllib.request.Request(
                url, data=body, headers={"Content-Type": content_type}, method="POST"
            )
        else:
            url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{page_id}/feed"
            body = urllib.parse.urlencode({"message": caption, "access_token": access_token}).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=body,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                method="POST",
            )

        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            fb_id = data.get("post_id") or data.get("id") or ""
            fb_url = f"https://www.facebook.com/{fb_id}" if fb_id else f"https://www.facebook.com/{page_id}"
            return {"success": True, "facebook_post_id": fb_id, "url": fb_url, "raw": data}
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"Error Meta Graph API ({e.code}): {err_body}") from e
