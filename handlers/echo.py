from aiogram import F, Router
from aiogram.types import Message
from keyboards import menu_kb

router = Router()

@router.message(F.text & ~F.content_type.in_(["sticker", "photo", "voice"]))
async def echo_handler(message: Message) -> None:
    await message.answer(
        "Я не понял эту команду. Выбери действие в меню:",
        reply_markup=menu_kb,
    )
