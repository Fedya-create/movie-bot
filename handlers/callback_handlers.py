from aiogram import Router, F
from aiogram.types import CallbackQuery
from database.db import Database
from keyboards.inline import admin_panel_keyboard
from utils.helpers import movie_list_keyboard

router = Router()
db = Database()

@router.callback_query(F.data == "admin_panel")
async def back_to_admin_panel(callback: CallbackQuery):
    if not await db.is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    await callback.message.edit_text("🔧 Admin panel", reply_markup=admin_panel_keyboard())
    await callback.answer()

@router.callback_query(F.data.startswith("movies_page_"))
async def movies_pagination(callback: CallbackQuery):
    _, page_str, action = callback.data.split("_")
    page = int(page_str)
    movies = await db.get_all_movies(limit=10, offset=(page-1)*10)
    text, markup = await movie_list_keyboard(movies, page, action)
    await callback.message.edit_text(text, reply_markup=markup)
    await callback.answer()

@router.callback_query(F.data == "search_movie")
async def search_prompt(callback: CallbackQuery):
    await callback.message.answer("🔍 Kino nomini kiriting:")
    await callback.answer()

@router.message(F.text)
async def user_search_movies(message):
    query = message.text.strip()
    movies = await db.search_movies_by_name(query, limit=5, offset=0)
    if not movies:
        await message.answer("❌ Hech qanday kino topilmadi.")
        return
    from keyboards.inline import search_results_keyboard
    await message.answer("📋 Natijalar:", reply_markup=search_results_keyboard(movies))