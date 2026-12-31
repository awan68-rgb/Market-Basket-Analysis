"""Hash kata sandi (PBKDF2-SHA256, tanpa library tambahan)."""
import hashlib
import hmac
import secrets

_ITER = 200_000


def hash_password(pw: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), _ITER).hex()
    return f"{salt}${dk}"


def verify_password(pw: str, stored: str) -> bool:
    if not stored or "$" not in str(stored):
        return False
    salt, dk = str(stored).split("$", 1)
    cand = hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), _ITER).hex()
    return hmac.compare_digest(cand, dk)
