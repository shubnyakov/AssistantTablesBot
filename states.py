from aiogram.fsm.state import State, StatesGroup


class TableForm(StatesGroup):
    table_name = State()
    columns_count = State()
    column_name = State()


class RecordForm(StatesGroup):
    table_name = State()  # выбираем таблицу
    field = State()  # универсальное состояние «введите очередное поле»
