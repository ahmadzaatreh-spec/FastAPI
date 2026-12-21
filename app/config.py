import os


# Redis configuration

REDIS_URL = os.environ["REDIS_URL"]

if not REDIS_URL.strip():
    raise RuntimeError("REDIS_URL must not be empty")


# JWT configuration

JWT_SECRET_KEY = os.environ["JWT_SECRET_KEY"]

JWT_ALGORITHM = os.getenv(
    "JWT_ALGORITHM",
    "HS256"
)

JWT_EXPIRATION_MINUTES = int(
    os.getenv("JWT_EXPIRATION_MINUTES", "30")
)


# Security validation

if len(JWT_SECRET_KEY.encode("utf-8")) < 32:
    raise RuntimeError(
        "JWT_SECRET_KEY must be at least 32 bytes long"
    )

if JWT_ALGORITHM != "HS256":
    raise RuntimeError(
        "JWT_ALGORITHM must be HS256"
    )

if not 1 <= JWT_EXPIRATION_MINUTES <= 60:
    raise RuntimeError(
        "JWT_EXPIRATION_MINUTES must be between 1 and 60"
    )