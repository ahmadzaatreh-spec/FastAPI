from hashlib import sha256

from fastapi import Depends, HTTPException, Request
from redis.exceptions import RedisError

from app.core.dependencies import get_current_user
from app.core.redis_client import redis_client
from app.models.user import User


RATE_LIMIT_SCRIPT = """
local count = redis.call('INCR', KEYS[1])

if count == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end

return {count, redis.call('TTL', KEYS[1])}
"""


def validate_rate_limit(
    limit: int,
    window: int
) -> None:

    if limit <= 0:
        raise ValueError(
            "Rate limit must be greater than zero"
        )

    if window <= 0:
        raise ValueError(
            "Rate limit window must be greater than zero"
        )


def check_rate_limit(
    scope: str,
    identifier: str,
    limit: int,
    window: int
) -> None:

    validate_rate_limit(limit, window)

    identifier_hash = sha256(
        identifier.encode()
    ).hexdigest()

    key = f"rate_limit:{scope}:{identifier_hash}"

    try:
        count, ttl = redis_client.eval(
            RATE_LIMIT_SCRIPT,
            1,
            key,
            window
        )

    except RedisError as exc:
        raise HTTPException(
            status_code=503,
            detail="Service temporarily unavailable."
        ) from exc

    if count > limit:
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please try again later.",
            headers={
                "Retry-After": str(max(ttl, 1))
            }
        )


def rate_limit(
    scope: str,
    limit: int,
    window: int
):

    validate_rate_limit(limit, window)

    def dependency(request: Request) -> None:

        client_ip = (
            request.client.host
            if request.client
            else "unknown"
        )

        check_rate_limit(
            scope=scope,
            identifier=client_ip,
            limit=limit,
            window=window
        )

    return dependency


def user_rate_limit(
    scope: str,
    limit: int,
    window: int
):

    validate_rate_limit(limit, window)

    def dependency(
        user: User = Depends(get_current_user)
    ) -> None:

        check_rate_limit(
            scope=scope,
            identifier=str(user.id),
            limit=limit,
            window=window
        )

    return dependency