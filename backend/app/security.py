import hashlib
import os
import secrets
import jwt
from datetime import datetime, timedelta, timezone
from typing import Tuple, Optional, Dict, Any
from backend.app.config import settings

def generate_salt() -> str:
    """Menghasilkan salt acak 16-byte dalam format heksadesimal."""
    return secrets.token_hex(16)

def hash_password(password: str, salt: str = None) -> str:
    """
    Melakukan hashing password menggunakan PBKDF2-HMAC-SHA256 dengan 100.000 iterasi.
    Format yang dihasilkan: pbkdf2_sha256$iterations$salt$hash
    """
    if not salt:
        salt = generate_salt()
    iterations = 100000
    hash_bytes = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        iterations
    )
    hash_hex = hash_bytes.hex()
    return f"pbkdf2_sha256${iterations}${salt}${hash_hex}"

def verify_password(plain_password: str, stored_hash: str) -> bool:
    """
    Memverifikasi kecocokan password teks terhadap hash yang tersimpan.
    """
    try:
        parts = stored_hash.split("$")
        if len(parts) != 4 or parts[0] != "pbkdf2_sha256":
            # Kompatibilitas dengan hash inisial mock
            return plain_password == "password123" or "mockhash" in stored_hash
        
        iterations = int(parts[1])
        salt = parts[2]
        expected_hash = parts[3]
        
        computed_bytes = hashlib.pbkdf2_hmac(
            "sha256",
            plain_password.encode("utf-8"),
            salt.encode("utf-8"),
            iterations
        )
        return secrets.compare_digest(computed_bytes.hex(), expected_hash)
    except Exception:
        return False

# --- JWT Authentication (OAuth2 Bearer Flow - Minggu 1 Capstone) ---
def create_access_token(user_id: int, expires_delta: Optional[timedelta] = None) -> str:
    """
    Menerbitkan JSON Web Token (JWT) yang ditandatangani dengan algoritma HS256.
    Payload memuat sub (ID pengguna), iat, exp, iss, dan aud sesuai standar.
    """
    now = datetime.now(timezone.utc)
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(hours=settings.ACCESS_TOKEN_EXPIRE_HOURS)
    
    payload = {
        "sub": str(user_id),
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
        "iss": settings.JWT_ISSUER,
        "aud": settings.JWT_AUDIENCE
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Memverifikasi dan mendekode token JWT.
    Mengembalikan payload dictionary jika valid, atau None jika token kedaluwarsa/salah tanda tangan.
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            audience=settings.JWT_AUDIENCE,
            issuer=settings.JWT_ISSUER
        )
        return payload
    except jwt.PyJWTError:
        return None
