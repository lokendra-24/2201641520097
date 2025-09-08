import re
import random
import string

SHORTCODE_LEN = 7
SHORTCODE_ALPHABET = string.ascii_letters + string.digits

def is_valid_url(url: str) -> bool:
    # Basic check: must start with http:// or https://
    return bool(re.match(r"^https?://", url.strip(), re.IGNORECASE))

def generate_shortcode(n: int = SHORTCODE_LEN) -> str:
    return "".join(random.choice(SHORTCODE_ALPHABET) * 1 for _ in range(n))
