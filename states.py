from aiogram.fsm.state import State, StatesGroup


class TableForm(StatesGroup):
    table_name = State()
    columns_count = State()
    column_name = State()