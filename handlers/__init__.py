from aiogram import Router

from handlers import echo, tables, start, records


def setup_routers() -> Router:
    main_router = Router()
    main_router.include_router(start.router)
    main_router.include_router(tables.router)
    main_router.include_router(records.router)
    main_router.include_router(echo.router)
    return main_router