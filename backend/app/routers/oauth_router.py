

from fastapi import APIRouter, Request, HTTPException, Depends
from fastapi.responses import RedirectResponse, HTMLResponse
import httpx, os, secrets, base64, hashlib, time, urllib.parse as url
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories import channel_repo

router = APIRouter(prefix="/oauth", tags=["oauth"])

# Cấu hình OAuth cho các nền tảng
OAUTH_CFG = {
    "facebook": {
        "auth_url": "https://www.facebook.com/v23.0/dialog/oauth",
        "token_url": "https://graph.facebook.com/v23.0/oauth/access_token",
        "client_id": os.getenv("FB_APP_ID"),
        "client_secret": os.getenv("FB_APP_SECRET"),
        "redirect_uri": os.getenv("FB_REDIRECT_URI"),
        "scope": "pages_show_list,pages_manage_posts,pages_read_engagement,pages_manage_metadata,instagram_basic,instagram_content_publish",
        "use_pkce": False,
    },
    "tiktok": {
        "auth_url": "https://www.tiktok.com/v2/auth/authorize/",
        "token_url": "https://open.tiktokapis.com/v2/oauth/token/",
        "client_id": os.getenv("TIKTOK_CLIENT_KEY"),
        "client_secret": os.getenv("TIKTOK_CLIENT_SECRET"),
        "redirect_uri": os.getenv("TIKTOK_REDIRECT_URI"),
        "scope": "user.info.basic,video.upload",
        "use_pkce": False,
    },
    "youtube": {
        "auth_url": "https://accounts.google.com/o/oauth2/v2/auth",
        "token_url": "https://oauth2.googleapis.com/token",
        "client_id": os.getenv("YOUTUBE_CLIENT_ID"),
        "client_secret": os.getenv("YOUTUBE_CLIENT_SECRET"),
        "redirect_uri": os.getenv("YOUTUBE_REDIRECT_URI"),
        "scope": "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly",
        "use_pkce": True,
    },
    # "twitter": {
    #     "auth_url": "https://twitter.com/i/oauth2/authorize",
    #     "token_url": "https://api.twitter.com/2/oauth2/token",
    #     "client_id": os.getenv("X_CLIENT_ID"),
    #     "client_secret": os.getenv("X_CLIENT_SECRET"),
    #     "redirect_uri": os.getenv("X_REDIRECT_URI"),
    #     "scope": "tweet.write users.read tweet.read offline.access",
    #     "use_pkce": True,
    # },
}

# Lưu state/PKCE tạm thời. Production nên dùng Redis/DB.
STATE_MEM = {}

def _pkce_pair():
    verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode().rstrip("=")
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    return verifier, challenge

@router.get("/{provider}/start")
async def oauth_start(provider: str):
    cfg = OAUTH_CFG.get(provider)
    if not cfg:
        raise HTTPException(404, "Provider not supported")

    state = secrets.token_urlsafe(24)
    params = {
        "response_type": "code",
        "client_id": cfg["client_id"],
        "redirect_uri": cfg["redirect_uri"],
        "scope": cfg["scope"],
        "state": state,
    }
    if provider == "tiktok":
        params["client_key"] = cfg["client_id"]
        del params["client_id"]

    if cfg["use_pkce"]:
        verifier, challenge = _pkce_pair()
        STATE_MEM[state] = {"verifier": verifier, "provider": provider, "ts": time.time()}
        params["code_challenge"] = challenge
        params["code_challenge_method"] = "S256"
    else:
        STATE_MEM[state] = {"provider": provider, "ts": time.time()}

    url_auth = f'{cfg["auth_url"]}?{url.urlencode(params)}'
    return RedirectResponse(url_auth)

@router.get("/{provider}/callback")
async def oauth_callback(provider: str, code: str, state: str, db: Session = Depends(get_db)):
    rec = STATE_MEM.pop(state, None)
    if not rec or rec.get("provider") != provider or (time.time() - rec.get("ts", 0)) > 600:
        raise HTTPException(400, "Invalid or expired state token")

    cfg = OAUTH_CFG[provider]
    data = {
        "grant_type": "authorization_code",
        "redirect_uri": cfg["redirect_uri"],
        "code": code,
    }
    
    auth_header = None
    if provider == "tiktok":
        data["client_key"] = cfg["client_id"]
        data["client_secret"] = cfg["client_secret"]
    elif provider in ("facebook", "youtube"):
        data["client_id"] = cfg["client_id"]
        data["client_secret"] = cfg["client_secret"]
    # elif provider == "twitter":
    #     # Twitter/X dùng Basic Auth cho confidential client
    #     auth_str = f"{cfg['client_id']}:{cfg['client_secret']}"
    #     auth_header = {"Authorization": f"Basic {base64.b64encode(auth_str.encode()).decode()}"}
    #     # Không gửi client_id/secret trong body

    if cfg["use_pkce"]:
        data["code_verifier"] = rec.get("verifier")

    async with httpx.AsyncClient(timeout=20) as client:
        token_res = await client.post(cfg["token_url"], data=data, headers=auth_header)
    
    if token_res.status_code >= 400:
        raise HTTPException(token_res.status_code, detail=token_res.json())

    token_json = token_res.json()

    # Xử lý logic riêng cho từng nền tảng (lấy page, profile...)
    if provider == "facebook":
        await _handle_facebook_callback(db, cfg, token_json)
    elif provider == "tiktok":
        await _handle_tiktok_callback(db, cfg, token_json)
    elif provider == "youtube":
        await _handle_youtube_callback(db, cfg, token_json)
    # elif provider == "twitter":
    #     await _handle_twitter_callback(db, cfg, token_json)
    return
    html = """
    <script>
      if (window.opener) {
        window.opener.postMessage({ provider: "%s", success: true }, "*");
      }
      window.close();
    </script>
    <p>Authentication successful! You can close this window.</p>
    """ % provider
    return HTMLResponse(html)

async def _handle_facebook_callback(db: Session, cfg: dict, short_lived_token_json: dict):
    """Đổi short-lived token -> long-lived, lấy Pages và IG accounts, sau đó upsert vào DB."""
    async with httpx.AsyncClient(timeout=30) as client:
        # 1. Đổi sang long-lived user token
        r_long = await client.get(
            cfg["token_url"],
            params={
                "grant_type": "fb_exchange_token",
                "client_id": cfg["client_id"],
                "client_secret": cfg["client_secret"],
                "fb_exchange_token": short_lived_token_json["access_token"],
            },
        )
        r_long.raise_for_status()
        user_token = r_long.json()["access_token"]

        # 2. Lấy Facebook Pages
        r_pages = await client.get(
            "https://graph.facebook.com/v23.0/me/accounts",
            params={"access_token": user_token, "fields": "id,name,access_token,picture{url},connected_instagram_account{id,username,name,profile_picture_url}", "limit": 100}
        )
        r_pages.raise_for_status()
        pages = r_pages.json().get("data", [])

    # 3. Upsert Pages và IG accounts vào DB
    for p in pages:
        fb_channel = channel_repo.upsert(db, "facebook", p["id"], defaults={
            "name": p.get("name"),
            "access_token": p.get("access_token"),
            "avatar_url": p.get("picture", {}).get("data", {}).get("url"),
            "is_active": True,
        })

        ig_account = p.get("connected_instagram_account")
        if ig_account:
            channel_repo.upsert(db, "instagram", ig_account["id"], defaults={
                "name": ig_account.get("name") or ig_account.get("username"),
                "username": ig_account.get("username"),
                "access_token": p.get("access_token"), # IG dùng token của Page
                "avatar_url": ig_account.get("profile_picture_url"),
                "is_active": True,
                "source_ref_id": fb_channel.id, # Liên kết với FB Page
            })

async def _handle_tiktok_callback(db: Session, cfg: dict, token_json: dict):
    access = token_json["access_token"]
    refresh = token_json.get("refresh_token")
    expires_in = int(token_json.get("expires_in", 0) or 0)

    # 1) Lấy profile TikTok (open_id, display_name, avatar_url)
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(
            "https://open.tiktokapis.com/v2/user/info/",
            headers={"Authorization": f"Bearer {access}"},
            params={"fields": "open_id,display_name,avatar_url"}
        )
        r.raise_for_status()
        me = (r.json().get("data") or {}).get("user") or {}

    from datetime import datetime, timedelta
    expires_at = datetime.utcnow() + timedelta(seconds=expires_in) if expires_in else None

    channel_repo.upsert(db, "tiktok", me["open_id"], defaults={
        "name": me.get("display_name") or "TikTok",
        "username": me.get("display_name"),
        "avatar_url": me.get("avatar_url"),
        "access_token": access,
        "token_expires_at": expires_at,
        # Thuộc tính ORM là channel_metadata (cột DB tên 'metadata')
        "channel_metadata": {
            "refresh_token": refresh,
            "scopes": cfg.get("scope"),
        },
        "is_active": True,
    })

async def _handle_youtube_callback(db: Session, cfg: dict, token_json: dict):
    access = token_json["access_token"]
    refresh = token_json.get("refresh_token")
    expires_in = int(token_json.get("expires_in", 0) or 0)

    # 1) Lấy danh sách kênh YouTube của tài khoản
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(
            "https://www.googleapis.com/youtube/v3/channels",
            headers={"Authorization": f"Bearer {access}"},
            params={"part": "snippet", "mine": "true", "maxResults": 50}
        )
        r.raise_for_status()
        items = r.json().get("items", [])

    from datetime import datetime, timedelta
    expires_at = datetime.utcnow() + timedelta(seconds=expires_in) if expires_in else None

    for it in items:
        ch_id = it["id"]
        sn = it.get("snippet", {})
        thumb = (sn.get("thumbnails") or {}).get("default") or {}
        channel_repo.upsert(db, "youtube", ch_id, defaults={
            "name": sn.get("title") or "YouTube Channel",
            "username": sn.get("title"),
            "avatar_url": thumb.get("url"),
            "access_token": access,
            "token_expires_at": expires_at,
            "channel_metadata": {
                "refresh_token": refresh,
                "scopes": cfg.get("scope"),
            },
            "is_active": True,
        })
