from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from database import create_table
from states import TableForm

router = Router()


@router.message(TableForm.table_name)
async def process_table_name(message: Message, state: FSMContext) -> None:
    name = message.text.strip()

    if not name.isidentifier():
        await message.answer(
            "Название должно содержать только буквы, цифры и _, без пробелов. "
            "Попробуй снова.",
        )
        return

    await state.update_data(table_name=name, columns=[], current=0)
    await state.set_state(TableForm.columns_count)
    await message.answer("Шаг 2. Сколько столбцов будет в таблице? Введи число.")


@router.message(F.text, TableForm.columns_count)
async def process_columns_count(message: Message, state: FSMContext) -> None:
    if not message.text.isdigit() or int(message.text) <= 0:
        await message.answer("Введи целое число больше нуля.")
        return

    count = int(message.text)
    await state.update_data(columns_count=count, current=0)
    await state.set_state(TableForm.column_name)
    await message.answer(f"Шаг 3. Введи название столбца 1 из {count}.")


@router.message(TableForm.column_name)
async def process_column_name(message: Message, state: FSMContext) -> None:
    name = message.text.strip()

    if not name.isidentifier():
        await message.answer(
            "Название столбца — латиницей без пробелов. Попробуй снова.",
        )
        return

    data = await state.get_data()
    columns = data["columns"]
    columns.append(name)
    current = data["current"] + 1
    total = data["columns_count"]

    await state.update_data(columns=columns, current=current)

    if current < total:
        await message.answer(f"Введи название столбца {current + 1} из {total}.")
    else:
        info = create_table(data["table_name"], columns)
        await state.clear()

        await message.answer(
            f"Готово! Таблица «{data['table_name']}» создана.\n\n"
            f"Столбцов: {info['col_count']}\n"
            f"Названия: {', '.join(info['columns'])}\n",
        )
