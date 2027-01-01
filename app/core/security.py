import hashlib, hmac, os, time, jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

SECRET = os.getenv("SECRET_KEY", "local-dev-secret-change-me-32-bytes!")

def hash_password(pw: str, salt: bytes | None = None) -> str:
    salt = salt or os.urandom(16)
    return salt.hex() + ":" + hashlib.scrypt(pw.encode(), salt=salt, n=2**14, r=8, p=1).hex()

def verify(pw, stored):
    return hmac.compare_digest(hash_password(pw, bytes.fromhex(stored.split(":")[0])), stored)

def token(uid: int):
    return jwt.encode({"sub": str(uid), "exp": int(time.time()) + 7 * 86400}, SECRET, "HS256")

def current_user(cred=Depends(HTTPBearer())) -> int:
    try:
        return int(jwt.decode(cred.credentials, SECRET, ["HS256"])["sub"])
    except jwt.PyJWTError:
        raise HTTPException(401, "Please log in again")
