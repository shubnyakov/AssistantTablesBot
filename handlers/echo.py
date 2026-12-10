from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

router = Router()


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Настройка отменена.")


@router.message(F.text)
async def echo(message: Message) -> None:
    await message.answer(f"Вы написали: {message.text}")