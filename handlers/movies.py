from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from database.db import Database
from keyboards.inline import pagination_keyboard

router = Router()
db = Database()

# 1. AVVAL BUYRUQLARNI USHLOVCHI HANDLER
@router.message(Command("movies"))
async def show_all_movies(message: Message):
    # Birinchi sahifani olish (limit 5 ta)
    movies = await db.get_all_movies(limit=5, offset=0)
    total_count = await db.get_movies_count()
    
    # Sahifalar sonini hisoblash
    total_pages = (total_count // 5) + (1 if total_count % 5 > 0 else 0)
    
    if not movies:
        await message.answer("📭 Hozircha kinolar mavjud emas.")
        return

    # Endi tugmalar bilan birga chiqaramiz
    markup = pagination_keyboard(movies, 1, total_pages)
    await message.answer("🎬 Kinolar ro'yxati:", reply_markup=markup)


# 2. KEYIN KODNI USHLOVCHI HANDLER (Yuqoridagilardan o'tib ketgan xabarlar uchun)
@router.message(F.text & ~F.text.startswith("/"))
async def handle_movie_code(message: Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state is not None:
        return 

    code = message.text.strip()
    movie = await db.get_movie_by_code(code)
    
    if movie:
        await message.answer_video(
            video=movie["file_id"],
            caption=f"🎥 <b>{movie['name']}</b>\n\n{movie['description']}",
            protect_content=True,
            parse_mode="HTML"
        )
    else:
        await message.answer("❌ Kino topilmadi. Kodni tekshirib qaytadan yuboring.")

@router.callback_query(F.data.startswith("get_movie_"))
async def send_movie_by_button(callback: CallbackQuery):
    movie_id = callback.data.split("_")[2]
    movie = await db.get_movie_by_id(int(movie_id))
    
    if movie:
        await db.increment_view_count(int(movie_id)) # Yuklanishni oshirish
        await callback.message.answer_video(
            video=movie["file_id"],
            caption=f"🎥 {movie['name']}\n👁 Yuklandi: {movie['view_count']} marta",
            protect_content=True
        )
    await callback.answer()

@router.callback_query(F.data.startswith("page_"))
async def change_page(callback: CallbackQuery):
    page = int(callback.data.split("_")[1])
    movies = await db.get_all_movies(limit=5, offset=(page-1)*5)
    total_count = await db.get_movies_count()
    total_pages = (total_count // 5) + (1 if total_count % 5 > 0 else 0)
    
    markup = pagination_keyboard(movies, page, total_pages)
    await callback.message.edit_text("🎬 Kinolar ro'yxati:", reply_markup=markup)
    await callback.answer()