import logging
from typing import Any, Callable, Coroutine, TypeVar, Union

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

# Configure logging
logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)

# Type variables for exception types
E = TypeVar("E", HTTPException, ValueError, TypeError)

# Generic exception handler type
ExceptionHandler = Callable[[Request, E], Coroutine[Any, Any, JSONResponse]]

# Specific handler types
HTTPExceptionHandler = Callable[
    [Request, HTTPException], Coroutine[Any, Any, JSONResponse]
]

ValidationExceptionHandler = Callable[
    [Request, Union[ValueError, TypeError]], Coroutine[Any, Any, JSONResponse]
]


def create_http_exception_handler() -> HTTPExceptionHandler:
    async def handler(request: Request, exc: HTTPException) -> JSONResponse:
        logger.error(
            f"HTTP Exception - Status: {exc.status_code} "
            f"Path: {request.url.path} "
            f"Detail: {exc.detail}"
        )

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": exc.status_code,
                    "message": exc.detail,
                    "path": request.url.path,
                }
            },
        )

    return handler


def create_validation_exception_handler() -> ValidationExceptionHandler:
    async def handler(
        request: Request, exc: Union[ValueError, TypeError]
    ) -> JSONResponse:
        logger.error(f"Validation Error - Path: {request.url.path} Detail: {str(exc)}")

        return JSONResponse(
            status_code=400,
            content={
                "error": {
                    "code": 400,
                    "message": str(exc),
                    "path": request.url.path,
                    "type": exc.__class__.__name__,
                }
            },
        )

    return handler


# Create handler instances
http_exception_handler = create_http_exception_handler()
validation_exception_handler = create_validation_exception_handler()
