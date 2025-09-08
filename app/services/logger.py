import requests
from app.core.config import get_settings

settings = get_settings()

def _post_log(body: dict):
    try:
        resp = requests.post(
            f"{settings.LOGGER_BASE_URL}/logs",
            json=body,
            headers={"Authorization": f"Bearer {settings.LOGGER_ACCESS_TOKEN}"},
            timeout=5,
        )
        # Don’t raise – just return whether it worked
        return resp.status_code, resp.text
    except Exception as e:
        # Swallow errors; service must NOT break core API
        return 0, str(e)

def log(stack: str, level: str, package: str, message: str):
    body = {"stack": stack, "level": level, "package": package, "message": message}
    _post_log(body)
