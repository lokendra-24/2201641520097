import requests, json

BASE = "http://20.244.56.144/evaluation-service"

# ====== FILL THESE EXACTLY ======
EMAIL = "nileshnp7248@gmail.com"
NAME = "Lokendra Prajapati"
ROLL_NO = "2201641520097"
ACCESS_CODE = "sAWTuR"   # 6 chars
MOBILE_NO = "9219527660"          # 10 digits
GITHUB_USERNAME = "https://github.com/lokendra-24"  # e.g. lokendra-24
# =================================

def pretty_err(resp):
    try:
        return json.dumps(resp.json(), indent=2)
    except Exception:
        return resp.text

def register():
    """POST /register -> returns clientID & clientSecret (only once)."""
    url = f"{BASE}/register"
    body = {
        "email": EMAIL,
        "name": NAME,
        "mobileNo": MOBILE_NO,
        "githubUsername": GITHUB_USERNAME,
        "rollNo": ROLL_NO,          # <-- REQUIRED
        "accessCode": ACCESS_CODE
    }
    try:
        r = requests.post(url, json=body, timeout=15)
        if r.status_code in (200, 201):
            data = r.json()
            print("[register] OK:\n", json.dumps(data, indent=2))
            return data
        elif r.status_code == 409:
            print("[register] 409 Already registered. Proceeding to auth; you'll need stored clientID/clientSecret.")
            return None
        else:
            print(f"[register] HTTP {r.status_code}:\n{pretty_err(r)}")
            return None
    except Exception as e:
        print("[register] exception:", e)
        return None

def auth(client_id: str, client_secret: str):
    """POST /auth -> returns access_token."""
    url = f"{BASE}/auth"
    body = {
        "email": EMAIL,
        "name": NAME,
        "rollNo": ROLL_NO,
        "accessCode": ACCESS_CODE,
        "clientID": client_id,
        "clientSecret": client_secret
    }
    try:
        r = requests.post(url, json=body, timeout=15)
        if r.status_code in (200, 201):
            data = r.json()
            token = data.get("access_token")
            print("\n=== ACCESS TOKEN ===\n", token, "\n====================\n")
            return token
        else:
            print(f"[auth] HTTP {r.status_code}:\n{pretty_err(r)}")
            return None
    except Exception as e:
        print("[auth] exception:", e)
        return None

def main():
    print("== REGISTER ==")
    reg = register()

    cid = csec = None
    if isinstance(reg, dict):
        cid = reg.get("clientID")
        csec = reg.get("clientSecret")

    if not cid or not csec:
        print("\n[info] If you were already registered, enter your saved credentials.")
        cid = input("Enter clientID: ").strip()
        csec = input("Enter clientSecret: ").strip()

    if not cid or not csec:
        print("Missing client credentials. Cannot continue.")
        return

    print("\n== AUTH ==")
    token = auth(cid, csec)
    if token:
        print("Copy this token into .env as LOGGER_ACCESS_TOKEN")
    else:
        print("Failed to obtain token.")

if __name__ == "__main__":
    main()
