import requests

BASE = "http://20.244.56.144/evaluation-service/logs"
token = "<PASTE_FULL_JWT_HERE>"

payload = {
    "stack": "backend",
    "level": "info",
    "package": "service",
    "message": "smoke test from local"
}
r = requests.post(BASE, json=payload, headers={"Authorization": f"Bearer {token}"}, timeout=10)
print(r.status_code, r.text)
