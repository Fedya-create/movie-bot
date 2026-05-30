from aiogram.fsm.state import State, StatesGroup

class AddMovie(StatesGroup):
    code = State()
    name = State()
    description = State()
    video = State()

class EditMovie(StatesGroup):
    movie_id = State()
    field = State()
    new_value = State()

class Broadcast(StatesGroup):
    message = State()