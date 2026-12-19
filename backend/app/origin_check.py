"""
Refuses requests sent by other websites.

Fovea has no sign-in, so without this any page open in the reader's browser could post
to it (CORS only stops a page reading the answer, not sending a simple request such as
an upload). Browsers always name the sending site in `Origin` on such requests. Tools
like curl send no Origin and are let through.
"""

import logging
from collections.abc import Awaitable, Callable
from urllib.parse import urlsplit

from fastapi import Request, Response, status
from fastapi.responses import JSONResponse

from app.config import get_settings

logger = logging.getLogger(__name__)


async def refuse_other_websites(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    origin = request.headers.get("origin")
    if origin is None or origin in get_settings().cors_origins:
        return await call_next(request)
    # The API's own /docs page.
    if urlsplit(origin).netloc == request.headers.get("host"):
        return await call_next(request)

    logger.warning("request from another website refused", extra={"origin": origin})
    return JSONResponse(
        {"detail": "Requests from this website are not allowed"},
        status_code=status.HTTP_403_FORBIDDEN,
    )
