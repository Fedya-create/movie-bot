from database.db import Database
from keyboards.inline import movie_list_keyboard

async def get_movie_list_keyboard(page: int, action: str):
    db = Database()
    movies = await db.get_all_movies(limit=10, offset=(page-1)*10)
    return await movie_list_keyboard(movies, page, action)

def paginate(items, page, per_page=10):
    total = len(items)
    start = (page - 1) * per_page
    end = start + per_page
    return items[start:end], (total + per_page - 1) // per_page