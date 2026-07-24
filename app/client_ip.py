from fastapi import Request


def get_client_ip(request: Request) -> str:
    """request.client.host is correct for local dev and direct connections.
    Once Caddy sits in front of this app (week 3), run uvicorn with
    --proxy-headers and --forwarded-allow-ips so Starlette trusts Caddy's
    X-Forwarded-For instead of seeing Caddy's own IP for every report."""
    return request.client.host if request.client else "0.0.0.0"
