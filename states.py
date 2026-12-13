from aiogram.fsm.state import State, StatesGroup


class TableForm(StatesGroup):
    table_name = State()
    columns_count = State()
    column_name = State()


class RecordForm(StatesGroup):
    field = State()


class DelRecordForm(StatesGroup):
    choose_id = State()
    confirm = State()


class EditRecordForm(StatesGroup):
    choose_id = State()
    choose_field = State()
    new_value = State()
