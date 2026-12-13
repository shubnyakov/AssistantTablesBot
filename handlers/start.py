from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from keyboards import menu_kb, cancel_kb
from states import TableForm

router = Router()


async def start_table_creation(message: Message, state: FSMContext) -> None:
    """Общая логика запуска сценария создания таблицы."""
    await state.clear()
    await state.set_state(TableForm.table_name)
    await message.answer(
        "Настроим базу данных.\n\n"
        "Шаг 1. Введи название таблицы, например: users",
        reply_markup=cancel_kb,
    )


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Что делаем?", reply_markup=menu_kb)


@router.callback_query(F.data == "create_table")
async def on_create_table(call: CallbackQuery, state: FSMContext) -> None:
    await call.answer()
    if call.message is None:
        return
    await start_table_creation(call.message, state)


@router.callback_query(F.data == "cancel")
async def on_cancel(call: CallbackQuery, state: FSMContext) -> None:
    await call.answer("Отменено")
    await state.clear()
    if call.message is not None:
        await call.message.answer("Возвращаюсь в меню.", reply_markup=menu_kb)
