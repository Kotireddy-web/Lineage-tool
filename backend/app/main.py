from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.core.config import settings
from app.core.limiter import limiter
from app.core.logger import setup_logging

setup_logging()

from app.api.routes import upload, parser, lineage, graph, impact, ai_reports, exports
from app.api.errors import (
    validation_exception_handler, 
    http_exception_handler, 
    parser_error_handler, 
    ParserError
)

app = FastAPI(title=settings.PROJECT_NAME)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(ParserError, parser_error_handler)

@app.get("/")
@limiter.limit("5/minute")
async def root(request: Request): # Slowapi needs request
    return {"message": "Welcome to LineageIQ API"}

app.include_router(upload.router, prefix="/api/upload", tags=["Upload"])
app.include_router(parser.router, prefix="/api/parser", tags=["Parser"])
app.include_router(lineage.router, prefix="/api/lineage", tags=["Lineage"])
app.include_router(graph.router, prefix="/api/graph", tags=["Graph"])
app.include_router(impact.router, prefix="/api/impact", tags=["Impact"])
app.include_router(ai_reports.router, prefix="/api/ai", tags=["AI"])
app.include_router(exports.router, prefix="/api/exports", tags=["Exports"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
