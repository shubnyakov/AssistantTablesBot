from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from database import add_record, get_table_info
from states import RecordForm

router = Router()


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Отменено.")


@router.message(Command("add"))
async def cmd_add(message: Message, state: FSMContext) -> None:
    await state.set_state(RecordForm.table_name)
    await message.answer("В какую таблицу добавить запись? Напиши её название.")


@router.message(F.text, RecordForm.table_name)
async def process_record_table(message: Message, state: FSMContext) -> None:
    table = message.text.strip()

    info = get_table_info(table)
    if info is None:
        await message.answer("Такой таблицы нет. Попробуй ещё раз.")
        return

    columns = info["columns"]
    await state.update_data(table_name=table, columns=columns, current=0, values=[])
    await state.set_state(RecordForm.field)
    await message.answer(f"Введи значение для столбца «{columns[0]}» (или /cancel):")


@router.message(F.text, RecordForm.field)
async def process_record_field(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    columns, current, values = data["columns"], data["current"], data["values"]

    values.append(message.text.strip())
    current += 1

    if current < len(columns):
        await state.update_data(current=current, values=values)
        await message.answer(f"Введи значение для столбца «{columns[current]}»:")
        return

    add_record(data["table_name"], columns, values)
    await state.clear()
    await message.answer("Запись добавлена ✅")
