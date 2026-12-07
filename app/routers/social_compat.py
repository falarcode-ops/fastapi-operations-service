import json
import os
from typing import Any, Dict, Optional
from fastapi import APIRouter, HTTPException
from app.database import get_db
from app.services.meta_publisher import publish_to_facebook_page, resolve_facebook_credentials

router = APIRouter(tags=["Publicador Social Meta / CORALIS-PS"])


def _serialize_post(row: Any) -> Dict[str, Any]:
    item = dict(row)
    for dt_k in ("created_at", "updated_at", "scheduled_at", "published_at"):
        if item.get(dt_k) is not None and hasattr(item[dt_k], "isoformat"):
            item[dt_k] = item[dt_k].isoformat()
    return item


@router.get("/v1/social-publisher/posts")
@router.get("/social-publisher/posts")
def list_social_posts(
    limit: int = 50,
    offset: int = 0,
    status: Optional[str] = None,
    channel: Optional[str] = None,
    search: Optional[str] = None,
):
    with get_db() as db:
        with db.cursor() as cur:
            conds, params = ["1=1"], []
            if status and status.upper() not in ("ALL", "TODOS"):
                conds.append("UPPER(status) = %s")
                params.append(status.upper())
            if search:
                conds.append("(title ILIKE %s OR base_content ILIKE %s)")
                params.extend([f"%{search}%", f"%{search}%"])
            if channel and channel.upper() not in ("ALL", "TODOS"):
                conds.append("target_platforms::text ILIKE %s")
                params.append(f"%{channel.lower()}%")
            where_sql = " AND ".join(conds)
            cur.execute(f"SELECT COUNT(*) AS total FROM social_posts WHERE {where_sql};", tuple(params))
            total = cur.fetchone()["total"]
            cur.execute(
                f"SELECT * FROM social_posts WHERE {where_sql} ORDER BY id DESC LIMIT %s OFFSET %s;",
                tuple(params + [limit, offset]),
            )
            return {"total": total, "posts": [_serialize_post(r) for r in cur.fetchall()]}


@router.get("/v1/social-publisher/posts/{post_id}")
@router.get("/social-publisher/posts/{post_id}")
def get_social_post_detail(post_id: int):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM social_posts WHERE id = %s;", (post_id,))
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Publicación no encontrada.")
            return _serialize_post(row)


@router.post("/v1/social-publisher/posts")
@router.post("/social-publisher/posts")
def create_social_post_compat(payload: Dict[str, Any]):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute(
                """
                INSERT INTO social_posts (title, base_content, target_platforms, media_urls, status, scheduled_at, author)
                VALUES (%s, %s, %s::jsonb, %s::jsonb, %s, %s, %s)
                RETURNING *;
                """,
                (
                    payload.get("title") or "Nueva publicación",
                    payload.get("base_content") or "",
                    json.dumps(payload.get("target_platforms") or ["facebook"]),
                    json.dumps(payload.get("media_urls") or []),
                    (payload.get("status") or "BORRADOR").upper(),
                    payload.get("scheduled_at") or None,
                    payload.get("author") or "ARQUEM",
                ),
            )
            row = _serialize_post(cur.fetchone())
            db.commit()
            return row


@router.put("/v1/social-publisher/posts/{post_id}")
@router.put("/social-publisher/posts/{post_id}")
def update_social_post_compat(post_id: int, payload: Dict[str, Any]):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM social_posts WHERE id = %s;", (post_id,))
            existing = cur.fetchone()
            if not existing:
                raise HTTPException(status_code=404, detail="Publicación no encontrada.")
            cur.execute(
                """
                UPDATE social_posts
                SET title = %s,
                    base_content = %s,
                    target_platforms = %s::jsonb,
                    media_urls = %s::jsonb,
                    status = %s,
                    scheduled_at = %s,
                    updated_at = NOW()
                WHERE id = %s
                RETURNING *;
                """,
                (
                    payload.get("title", existing["title"]),
                    payload.get("base_content", existing["base_content"]),
                    json.dumps(payload.get("target_platforms", existing["target_platforms"] or ["facebook"])),
                    json.dumps(payload.get("media_urls", existing["media_urls"] or [])),
                    (payload.get("status") or existing["status"] or "BORRADOR").upper(),
                    payload.get("scheduled_at", existing["scheduled_at"]) or None,
                    post_id,
                ),
            )
            row = _serialize_post(cur.fetchone())
            db.commit()
            return row


@router.delete("/v1/social-publisher/posts/{post_id}")
@router.delete("/social-publisher/posts/{post_id}")
def delete_social_post_compat(post_id: int):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("DELETE FROM social_posts WHERE id = %s RETURNING id;", (post_id,))
            if not cur.fetchone():
                raise HTTPException(status_code=404, detail="Publicación no encontrada.")
            db.commit()
            return {"deleted": True, "id": post_id}


@router.post("/v1/social-publisher/posts/{post_id}/trigger-now")
@router.post("/social-publisher/posts/{post_id}/trigger-now")
def trigger_social_post_now(post_id: int):
    static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM social_posts WHERE id = %s;", (post_id,))
            post = cur.fetchone()
            if not post:
                raise HTTPException(status_code=404, detail="Publicación no encontrada.")
            cur.execute("SELECT key, value FROM system_config;")
            cfg = {r["key"]: r["value"] for r in cur.fetchall()}
            page_id, token = resolve_facebook_credentials(cfg)
            try:
                res = publish_to_facebook_page(dict(post), page_id, token, static_dir)
            except ValueError as e:
                raise HTTPException(status_code=400, detail=str(e))
            except RuntimeError as e:
                raise HTTPException(status_code=502, detail=str(e))
            links = {"facebook": res["url"]}
            cur.execute(
                """
                UPDATE social_posts
                SET status = 'PUBLICADO',
                    published_at = NOW(),
                    published_links = %s::jsonb,
                    updated_at = NOW()
                WHERE id = %s
                RETURNING id, status, published_links;
                """,
                (json.dumps(links), post_id),
            )
            updated = dict(cur.fetchone())
            db.commit()
            return {
                "status": "success",
                "facebook_post_id": res["facebook_post_id"],
                "published_links": updated["published_links"],
            }
