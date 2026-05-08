from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class NetCanvasError(Exception):
    status_code: int = 500
    title: str = "Internal Server Error"

    def __init__(self, detail: str, status_code: int | None = None) -> None:
        super().__init__(detail)
        self.detail = detail
        if status_code is not None:
            self.status_code = status_code


class NotFoundError(NetCanvasError):
    status_code = 404
    title = "Not Found"


class ConflictError(NetCanvasError):
    status_code = 409
    title = "Conflict"


class UnauthorizedError(NetCanvasError):
    status_code = 401
    title = "Unauthorized"


class ForbiddenError(NetCanvasError):
    status_code = 403
    title = "Forbidden"


class ValidationError(NetCanvasError):
    status_code = 422
    title = "Unprocessable Entity"


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(NetCanvasError)
    async def netcanvas_error_handler(request: Request, exc: NetCanvasError) -> JSONResponse:
        slug = exc.title.lower().replace(" ", "-")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "type": f"https://netcanvas.io/errors/{slug}",
                "title": exc.title,
                "status": exc.status_code,
                "detail": exc.detail,
                "instance": str(request.url),
            },
        )
