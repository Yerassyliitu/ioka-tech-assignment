from http import HTTPStatus
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.containers import Container
from src.api.routes import transfers, accounts
from src.application.exceptions import ApplicationException
from src.api.errors import EXCEPTION_MAP, ErrorResponse

def create_app() -> FastAPI:
    container = Container()

    app = FastAPI(
        title="Currency Exchange Service (ioka Tech Assignment)",
        description="A service for currency transfers between accounts.",
        version="0.1.0"
    )

    @app.exception_handler(ApplicationException)
    async def application_exception_handler(request: Request, exc: ApplicationException):
        status_code, error_response = EXCEPTION_MAP.get(
            type(exc),
            (HTTPStatus.INTERNAL_SERVER_ERROR, ErrorResponse(
                code="INTERNAL_SERVER_ERROR",
                detail_en="Internal server error.",
                detail_ru="Внутренняя ошибка сервера."
            ))
        )
        return JSONResponse(
            status_code=status_code,
            content=error_response.model_dump(),
        )

    app.container = container
    app.include_router(accounts.router, prefix="/accounts", tags=["Accounts"])
    app.include_router(transfers.router, prefix="/transfers", tags=["Transfers"])

    @app.get("/health", tags=["Health"])
    async def health_check():
        return {"status": "ok"}

    return app

app = create_app()