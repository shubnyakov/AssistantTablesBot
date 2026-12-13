from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)


menu_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="📋 Создать таблицу", callback_data="create_table")],
        [InlineKeyboardButton(text="➕ Новая запись", callback_data="new_record")],
        [InlineKeyboardButton(text="👁 Просмотр записей", callback_data="view_records")],
        [InlineKeyboardButton(text="🗑 Удалить запись", callback_data="del_record")],
        [InlineKeyboardButton(text="✏️ Редактировать запись", callback_data="edit_record")],
    ],
)

cancel_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")],
    ],
)

def tables_kb(tables: list[str], action: str) -> InlineKeyboardMarkup:
    """Кнопки со списком таблиц. action — префикс: 'view', 'add', 'del' или 'edit'."""
    rows = [
        [InlineKeyboardButton(text=name, callback_data=f"{action}:{name}")]
        for name in tables
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)
