import logging
from datetime import datetime

from fastapi import FastAPI, Request
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Temporary implementation
class LogRequestMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        start_time = datetime.utcnow()

        logger.info(
            f"Request started - Method: {request.method} Path: {request.url.path}"
        )

        response = await call_next(request)

        duration = (datetime.utcnow() - start_time).total_seconds()

        logger.info(
            f"Request completed - Method: {request.method} "
            f"Path: {request.url.path} "
            f"Status: {response.status_code} "
            f"Duration: {duration:.3f}s"
        )

        return response


def setup_logging_middleware(app: FastAPI) -> None:
    app.add_middleware(LogRequestMiddleware)
