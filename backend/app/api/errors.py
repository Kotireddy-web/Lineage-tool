from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import logging

logger = logging.getLogger("lineageiq")

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation Error",
            "details": exc.errors()
        }
    )

async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status": exc.status_code
        }
    )

class ParserError(Exception):
    def __init__(self, message: str, line: int = None, details: str = None):
        self.message = message
        self.line = line
        self.details = details

async def parser_error_handler(request: Request, exc: ParserError):
    return JSONResponse(
        status_code=400,
        content={
            "error": exc.message,
            "line": exc.line,
            "details": exc.details
        }
    )
