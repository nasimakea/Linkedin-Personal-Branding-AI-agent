from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse, JSONResponse
import os
import secrets
import time
import json
import requests
from urllib.parse import urlencode
from dotenv import load_dotenv
from src.ai_agent import generate_post

# ------------------------------
# Initialize app and load env
# ------------------------------
app = FastAPI(title="LinkedIn Personal Branding AI Agent")
load_dotenv()

# ------------------------------
# LinkedIn OAuth configuration
# ------------------------------
CLIENT_ID = os.getenv("LINKEDIN_CLIENT_ID", "")
CLIENT_SECRET = os.getenv("LINKEDIN_CLIENT_SECRET", "")
REDIRECT_URI = os.getenv("LINKEDIN_REDIRECT_URI", "")
SCOPES = "r_liteprofile r_emailaddress w_member_social"

LINKEDIN_AUTH_URL = "https://www.linkedin.com/oauth/v2/authorization"
LINKEDIN_TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"
LINKEDIN_ME_URL = "https://api.linkedin.com/v2/me"
LINKEDIN_EMAIL_URL = "https://api.linkedin.com/v2/emailAddress?q=members&projection=(elements*(handle~))"
LINKEDIN_UGC_POSTS_URL = "https://api.linkedin.com/v2/ugcPosts"

# In-memory OAuth session store
OAUTH_SESSIONS = {}

# ------------------------------
# Helper function: headers
# ------------------------------
def _bearer_headers(token: str):
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "X-Restli-Protocol-Version": "2.0.0",
    }

# ------------------------------
# Home route
# ------------------------------
@app.get("/")
def home():
    return {"message": "LinkedIn Personal Branding AI Agent is running!"}

# ------------------------------
# Generate AI post (demo)
# ------------------------------
@app.get("/generate_post")
def create_post(
    name: str = "Nasim",
    role: str = "Data Analyst",
    industry: str = "AI",
    interests: str = "Machine Learning"
):
    post = generate_post(name, role, industry, interests)
    return {"post": post}

# ------------------------------
# OAuth: Login
# ------------------------------
@app.get("/auth/linkedin/login")
def linkedin_login():
    if not (CLIENT_ID and REDIRECT_URI):
        raise HTTPException(status_code=500, detail="OAuth env vars not set")
    state = secrets.token_urlsafe(16)
    OAUTH_SESSIONS[state] = {}
    params = {
        "response_type": "code",
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "scope": SCOPES,
        "state": state,
    }
    return RedirectResponse(f"{LINKEDIN_AUTH_URL}?{urlencode(params)}")

# ------------------------------
# OAuth: Callback
# ------------------------------
@app.get("/auth/linkedin/callback")
def linkedin_callback(code: str = "", state: str = ""):
    if state not in OAUTH_SESSIONS:
        raise HTTPException(status_code=400, detail="Invalid OAuth state")

    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": REDIRECT_URI,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
    }

    token_res = requests.post(LINKEDIN_TOKEN_URL, data=data, timeout=30)
    if token_res.status_code != 200:
        raise HTTPException(status_code=token_res.status_code, detail=token_res.text)

    tok = token_res.json()
    access_token = tok["access_token"]
    expires_in = tok.get("expires_in", 0)

    me = requests.get(LINKEDIN_ME_URL, headers=_bearer_headers(access_token), timeout=30).json()
    member_id = me.get("id", "")

    OAUTH_SESSIONS[state] = {
        "access_token": access_token,
        "expires_at": int(time.time()) + int(expires_in),
        "member_id": member_id,
    }

    return JSONResponse({"ok": True, "member_id": member_id, "expires_in": expires_in})

# ------------------------------
# LinkedIn profile info
# ------------------------------
@app.get("/linkedin/me")
def linkedin_me(state: str):
    sess = OAUTH_SESSIONS.get(state)
    if not sess:
        raise HTTPException(status_code=401, detail="No session. Login first.")

    me = requests.get(LINKEDIN_ME_URL, headers=_bearer_headers(sess["access_token"]), timeout=30).json()
    email = requests.get(LINKEDIN_EMAIL_URL, headers=_bearer_headers(sess["access_token"]), timeout=30).json()
    return {"me": me, "email": email}

# ------------------------------
# Post to LinkedIn
# ------------------------------
@app.post("/linkedin/post")
def linkedin_post(state: str, text: str):
    sess = OAUTH_SESSIONS.get(state)
    if not sess:
        raise HTTPException(status_code=401, detail="No session. Login first.")

    payload = {
        "author": f"urn:li:person:{sess['member_id']}",
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": text},
                "shareMediaCategory": "NONE"
            }
        },
        "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"}
    }

    res = requests.post(
        LINKEDIN_UGC_POSTS_URL,
        headers=_bearer_headers(sess["access_token"]),
        data=json.dumps(payload),
        timeout=30
    )

    if res.status_code not in (201, 202):
        raise HTTPException(status_code=res.status_code, detail=res.text)

    return {"ok": True, "result": res.json() if res.text else {}}


                                                       

                                                                                                                                                                                                                                                                                                                                                                                                                                                                    