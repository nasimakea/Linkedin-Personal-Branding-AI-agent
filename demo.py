import requests
import json

# ==============================
# CONFIG: change these as needed
# ==============================
BASE_URL = "http://0.0.0.0:8000"  # or your Codespace URL
STATE = "PASTE_YOUR_OAUTH_STATE_HERE"  # get from /auth/linkedin/callback after login

# ------------------------------
# 1️⃣ Generate AI post
# ------------------------------
gen_post_url = f"{BASE_URL}/generate_post"
params = {
    "name": "Nasim",
    "role": "Data Analyst",
    "industry": "AI",
    "interests": "Machine Learning"
}

response = requests.get(gen_post_url, params=params)
if response.status_code == 200:
    post_text = response.json()["post"]
    print("✅ Generated Post:\n", post_text)
else:
    print("❌ Error generating post:", response.text)
    exit(1)

# ------------------------------
# 2️⃣ Post to LinkedIn
# ------------------------------
post_url = f"{BASE_URL}/linkedin/post"
payload = {
    "state": STATE,
    "text": post_text
}

res = requests.post(post_url, data=payload)
if res.status_code in (200, 201):
    print("\n✅ Successfully posted to LinkedIn!")
    print("Response:", json.dumps(res.json(), indent=2))
else:
    print("\n❌ Failed to post:", res.status_code, res.text)