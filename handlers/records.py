import sqlite3

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from database import (
    add_record,
    get_table_info,
    get_records,
    delete_record,
    update_record,
    list_tables,
    sanitize_name,
)
from keyboards import cancel_kb, menu_kb, tables_kb
from states import RecordForm, DelRecordForm, EditRecordForm

router = Router()


def format_records(records: list[sqlite3.Row], pk: str, limit: int = 10) -> str:
    shown = records[-limit:] if len(records) > limit else records
    text = "\n".join(
        f"ID {r[pk]}: "
        + " | ".join(f"{c}: {r[c]}" for c in r.keys() if c != pk)
        for r in shown
    )
    if len(records) > limit:
        text = f"…и ещё {len(records) - limit} более ранних\n\n" + text
    return text[:3800]


async def show_records(target: Message, table_name: str) -> None:
    """Общий вывод записей для view/удаления/редактирования."""
    info = get_table_info(table_name)
    if info is None:
        await target.answer(f"Таблицы «{table_name}» больше нет.", reply_markup=menu_kb)
        return

    records = get_records(table_name)
    if not records:
        await target.answer("В таблице нет записей.", reply_markup=menu_kb)
        return

    text = format_records(records, info["pk"])
    await target.answer(f"Записи в таблице «{table_name}»:\n\n{text}", reply_markup=menu_kb)




# ---------- Просмотр записей ----------

async def start_view(target: Message) -> None:
    tables = list_tables()
    if not tables:
        await target.answer("Пока нет ни одной таблицы. Сначала создайте её.", reply_markup=menu_kb)
        return
    await target.answer("Какую таблицу посмотреть?", reply_markup=tables_kb(tables, "view"))


@router.message(Command("view"))
async def cmd_view(message: Message) -> None:
    await start_view(message)


@router.callback_query(F.data == "view_records")
async def on_view_records(call: CallbackQuery) -> None:
    await call.answer()
    if call.message is None:
        return
    await start_view(call.message)


@router.callback_query(F.data.startswith("view:"))
async def cb_view_table(call: CallbackQuery) -> None:
    await call.answer()
    if call.message is None:
        return
    await show_records(call.message, call.data.split(":", 1)[1])



# ---------- Добавление записи ----------

async def start_add_record(target: Message, state: FSMContext) -> None:
    tables = list_tables()
    if not tables:
        await target.answer("Пока нет ни одной таблицы. Сначала создайте её.", reply_markup=menu_kb)
        return
    await state.set_state(RecordForm.field)  # состояние нужно, чтобы не мешать другим диалогам
    await state.update_data(table_name=None)
    await target.answer("В какую таблицу добавить запись?", reply_markup=tables_kb(tables, "add"))


@router.message(Command("add"))
async def cmd_add(message: Message, state: FSMContext) -> None:
    await start_add_record(message, state)


@router.callback_query(F.data == "new_record")
async def on_new_record(call: CallbackQuery, state: FSMContext) -> None:
    await call.answer()
    if call.message is None:
        return
    await start_add_record(call.message, state)


@router.callback_query(F.data.startswith("add:"))
async def cb_add_table(call: CallbackQuery, state: FSMContext) -> None:
    await call.answer()
    if call.message is None:
        return

    table = sanitize_name(call.data.split(":", 1)[1])
    info = get_table_info(table)
    if info is None:
        await call.message.answer("Такой таблицы больше нет. Попробуйте через /add ещё раз.")
        return

    columns = info["columns"]
    await state.update_data(table_name=table, columns=columns, current=0, values=[])
    await call.message.answer(
        f"Таблица «{table}». Введи значение для «{columns[0]}» (или /cancel):",
        reply_markup=cancel_kb,
    )


@router.message(F.text, RecordForm.field)
async def process_record_field(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    columns, current, values = data["columns"], data["current"], data["values"]

    values.append(message.text.strip())
    current += 1

    if current < len(columns):
        await state.update_data(current=current, values=values)
        await message.answer(f"Введи значение для столбца «{columns[current]}»:", reply_markup=cancel_kb)
        return

    add_record(data["table_name"], columns, values)
    await state.clear()
    await message.answer("Запись добавлена ✅", reply_markup=menu_kb)

# ---------- Удаление записи ----------

@router.callback_query(F.data == "del_record")
async def on_del_record(call: CallbackQuery, state: FSMContext) -> None:
    await call.answer()
    if call.message is None:
        return
    tables = list_tables()
    if not tables:
        await call.message.answer("Нет таблиц — удалять нечего.", reply_markup=menu_kb)
        return
    await state.set_state(DelRecordForm.choose_id)
    await state.update_data(table_name=None)
    await call.message.answer("Из какой таблицы удалить запись?", reply_markup=tables_kb(tables, "del"))


@router.callback_query(F.data.startswith("del:"))
async def cb_del_table(call: CallbackQuery, state: FSMContext) -> None:
    await call.answer()
    if call.message is None:
        return

    table = sanitize_name(call.data.split(":", 1)[1])
    info = get_table_info(table)
    if info is None:
        await call.message.answer("Такой таблицы больше нет.")
        return

    records = get_records(table)
    if not records:
        await state.clear()
        await call.message.answer("В таблице нет записей.", reply_markup=menu_kb)
        return

    text = format_records(records, info["pk"])
    await state.update_data(table_name=table, pk=info["pk"])
    await call.message.answer(
        f"Записи в таблице «{table}»:\n\n{text}\n\nВведите ID записи для удаления:",
        reply_markup=cancel_kb,
    )


@router.message(F.text, DelRecordForm.choose_id)
async def del_choose_id(message: Message, state: FSMContext) -> None:
    if not message.text.strip().isdigit():
        await message.answer("Введите число — ID записи.", reply_markup=cancel_kb)
        return

    data = await state.get_data()
    row_id = int(message.text)

    records = get_records(data["table_name"])
    if not any(r[data["pk"]] == row_id for r in records):
        await message.answer("Записи с таким ID нет. Посмотри список выше и введи снова.")
        return

    await state.update_data(row_id=row_id)
    await state.set_state(DelRecordForm.confirm)
    await message.answer("Точно удалить? Напиши ровно «да» для подтверждения.", reply_markup=cancel_kb)


@router.message(DelRecordForm.confirm, F.text.lower() == "да")
async def del_confirm(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    delete_record(data["table_name"], data["row_id"])
    await state.clear()
    await message.answer("Запись удалена.", reply_markup=menu_kb)


@router.message(DelRecordForm.confirm)
async def del_reject(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Удаление отменено.", reply_markup=menu_kb)


# ---------- Редактирование записи ----------

@router.callback_query(F.data == "edit_record")
async def on_edit_record(call: CallbackQuery, state: FSMContext) -> None:
    await call.answer()
    if call.message is None:
        return
    tables = list_tables()
    if not tables:
        await call.message.answer("Нет таблиц — редактировать нечего.", reply_markup=menu_kb)
        return
    await state.set_state(EditRecordForm.choose_id)
    await state.update_data(table_name=None)
    await call.message.answer("В какой таблице редактируем запись?", reply_markup=tables_kb(tables, "edit"))


@router.callback_query(F.data.startswith("edit:"))
async def cb_edit_table(call: CallbackQuery, state: FSMContext) -> None:
    await call.answer()
    if call.message is None:
        return

    table = sanitize_name(call.data.split(":", 1)[1])
    info = get_table_info(table)
    if info is None:
        await call.message.answer("Такой таблицы больше нет.")
        return

    records = get_records(table)
    if not records:
        await state.clear()
        await call.message.answer("В таблице нет записей.", reply_markup=menu_kb)
        return

    text = format_records(records, info["pk"])
    await state.update_data(table_name=table, columns=info["columns"])
    await call.message.answer(
        f"Записи в таблице «{table}»:\n\n{text}\n\nВведите ID записи:",
        reply_markup=cancel_kb,
    )


@router.message(F.text, EditRecordForm.choose_id)
async def edit_choose_id(message: Message, state: FSMContext) -> None:
    if not message.text.strip().isdigit():
        await message.answer("Введите число — ID записи.", reply_markup=cancel_kb)
        return

    data = await state.get_data()
    row_id = int(message.text)

    records = get_records(data["table_name"])
    if not any(r["id"] == row_id for r in records):
        await message.answer("Записи с таким ID нет. Посмотри список выше и введи снова.")
        return

    await state.update_data(row_id=row_id)
    await state.set_state(EditRecordForm.choose_field)
    await message.answer(
        f"Какое поле меняем? Доступны: {' | '.join(data['columns'])}",
        reply_markup=cancel_kb,
    )


@router.message(F.text, EditRecordForm.choose_field)
async def edit_choose_field(message: Message, state: FSMContext) -> None:
    field = sanitize_name(message.text)
    data = await state.get_data()

    if field not in data["columns"]:
        await message.answer(
            f"Такого поля нет. Доступны: {' | '.join(data['columns'])}",
            reply_markup=cancel_kb,
        )
        return

    await state.update_data(field=field)
    await state.set_state(EditRecordForm.new_value)
    await message.answer(f"Введите новое значение для «{field}»:", reply_markup=cancel_kb)


@router.message(F.text, EditRecordForm.new_value)
async def edit_new_value(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    update_record(data["table_name"], data["row_id"], data["field"], message.text.strip())
    await state.clear()
    await message.answer("Запись обновлена ✅", reply_markup=menu_kb)
