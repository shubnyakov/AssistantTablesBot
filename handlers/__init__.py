from aiogram import Router

from handlers import echo, table_form, start


def setup_routers() -> Router:
    main_router = Router()
    main_router.include_router(start.router)
    main_router.include_router(table_form.router)
    main_router.include_router(echo.router)
    return main_router