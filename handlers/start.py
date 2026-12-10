from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from states import TableForm

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(TableForm.table_name)
    await message.answer(
        "Настроим базу данных.\n\n"
        "Шаг 1. Введи название таблицы (латиницей, без пробелов), "
        "например: users",
    )
