from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from database import create_table, table_exists, sanitize_name
from states import TableForm
from keyboards import menu_kb, cancel_kb

router = Router()


@router.callback_query(F.data == "create_table")
async def on_create_table(call: CallbackQuery, state: FSMContext) -> None:
    await call.answer()
    if call.message is None:
        return
    await state.clear()
    await state.set_state(TableForm.table_name)
    await call.message.answer(
        "Настроим базу данных.\n\n"
        "Шаг 1. Введи название таблицы, например: users",
        reply_markup=cancel_kb,
    )


@router.message(F.text, TableForm.table_name)
async def process_table_name(message: Message, state: FSMContext) -> None:
    name = sanitize_name(message.text)
    if not name:
        await message.answer(
            "Название не может быть пустым. Попробуй снова.",
            reply_markup=cancel_kb,
        )
        return

    if table_exists(name):
        await message.answer(
            f"Таблица «{name}» уже существует. Введи другое название.",
            reply_markup=cancel_kb,
        )
        return

    await state.update_data(table_name=name, columns=[], current=0)
    await state.set_state(TableForm.columns_count)
    await message.answer(
        f"Принято как: `{name}`\n\nШаг 2. Сколько столбцов будет в таблице? Введи число.",
        reply_markup=cancel_kb,
    )


@router.message(F.text, TableForm.columns_count)
async def process_columns_count(message: Message, state: FSMContext) -> None:
    if not message.text.isdigit() or int(message.text) <= 0:
        await message.answer("Введи целое число больше нуля.", reply_markup=cancel_kb)
        return

    count = int(message.text)
    if count > 20:
        await message.answer("Максимум 20 столбцов. Введи число поменьше.", reply_markup=cancel_kb)
        return

    await state.update_data(columns_count=count, current=0)
    await state.set_state(TableForm.column_name)
    await message.answer(f"Шаг 3. Введи название столбца 1 из {count}.", reply_markup=cancel_kb)


@router.message(F.text, TableForm.column_name)
async def process_column_name(message: Message, state: FSMContext) -> None:
    name = sanitize_name(message.text)
    if not name:
        await message.answer(
            "Название столбца не может быть пустым. Попробуй снова.",
            reply_markup=cancel_kb,
        )
        return

    data = await state.get_data()
    columns = data["columns"]

    if name in columns:
        await message.answer(
            f"Столбец «{name}» уже есть в этой таблице. Введи другое название.",
            reply_markup=cancel_kb,
        )
        return

    columns.append(name)
    current = data["current"] + 1
    total = data["columns_count"]

    await state.update_data(columns=columns, current=current)

    if current < total:
        await message.answer(
            f"Введи название столбца {current + 1} из {total}.",
            reply_markup=cancel_kb,
        )
    else:
        info = create_table(data["table_name"], columns)
        await state.clear()
        await message.answer(
            f"Готово! Таблица «{data['table_name']}» создана.\n\n"
            f"Столбцов: {info['col_count']}\n"
            f"Названия: {', '.join(info['columns'])}",
            reply_markup=menu_kb,
        )
