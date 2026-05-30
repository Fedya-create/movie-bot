from filters.admin_filter import IsAdmin
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import Database
from keyboards.inline import (
    admin_panel_keyboard, cancel_keyboard, 
    main_menu_keyboard, admin_list_keyboard,
    movie_list_keyboard, edit_field_keyboard,
    confirm_keyboard
)

router = Router()
router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())
db = Database()

# --- STATE'LAR ---
class SearchState(StatesGroup):
    waiting_for_query = State()

class AddMovieState(StatesGroup):
    waiting_for_code = State()
    waiting_for_name = State()
    waiting_for_description = State()
    waiting_for_video = State()

class BroadcastState(StatesGroup):
    waiting_for_message = State()

class EditMovieState(StatesGroup):
    waiting_for_field = State()
    waiting_for_new_value = State()

class AdminManageState(StatesGroup):
    waiting_for_admin_id = State()

class RemoveAdminState(StatesGroup):
    waiting_for_admin_id = State()

# --- ASOSIY ADMIN PANEL ---
@router.message(Command("admin"))
async def admin_panel(message: Message):
    user_id = message.from_user.id
    if not await db.is_admin(user_id):
        return
    is_super = await db.is_super_admin(user_id)
    markup = admin_panel_keyboard(is_super=is_super)
    await message.answer("🔧 Admin panel", reply_markup=markup)

# --- STATISTIKA ---
@router.callback_query(F.data == "stats")
async def show_stats(callback: CallbackQuery):
    users = await db.get_users_count()
    movies = await db.get_movies_count()
    await callback.message.edit_text(
        f"📊 **Bot Statistikasi**\n\n"
        f"👥 Foydalanuvchilar: `{users}` ta\n"
        f"🎬 Kinolar soni: `{movies}` ta",
        reply_markup=cancel_keyboard(),
        parse_mode="Markdown"
    )

# --- REKLAMA (BROADCAST) ---
@router.callback_query(F.data == "broadcast")
async def broadcast_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text("📢 Reklama xabarini yuboring (matn yoki rasm/video):", reply_markup=cancel_keyboard())
    await state.set_state(BroadcastState.waiting_for_message)

@router.message(BroadcastState.waiting_for_message)
async def send_broadcast(message: Message, state: FSMContext):
    users = await db.get_all_users()
    count = 0
    for user_id in users:
        try:
            await message.send_copy(chat_id=user_id)
            count += 1
        except:
            continue
    # Admin panelga qaytishda is_super ni olish kerak
    is_super = await db.is_super_admin(message.from_user.id)
    await message.answer(f"✅ Reklama {count} ta foydalanuvchiga yuborildi.", reply_markup=admin_panel_keyboard(is_super=is_super))
    await state.clear()

# --- ADMINLARNI BOSHQARISH (faqat super admin) ---
@router.callback_query(F.data == "manage_admins")
async def manage_admins(callback: CallbackQuery):
    if not await db.is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Bu funksiya faqat super admin uchun!", show_alert=True)
        return
    admins = await db.get_all_admins()  # [{id: 123, is_super: True}, ...]
    if not admins:
        text = "👥 **Adminlar ro‘yxati:**\n\nHech qanday admin yo‘q."
    else:
        lines = []
        for a in admins:
            super_label = "🌟 SUPER" if a['is_super'] else "👤 admin"
            lines.append(f"{super_label} `{a['id']}`")
        text = "👥 **Adminlar ro‘yxati:**\n\n" + "\n".join(lines)
    await callback.message.edit_text(text, reply_markup=admin_list_keyboard(), parse_mode="Markdown")

# --- KINO QO'SHISH ---
@router.callback_query(F.data == "add_movie")
async def add_movie_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text("📝 Yangi kino kodini kiriting:", reply_markup=cancel_keyboard())
    await state.set_state(AddMovieState.waiting_for_code)

@router.message(AddMovieState.waiting_for_code)
async def add_movie_code(message: Message, state: FSMContext):
    await state.update_data(code=message.text.strip())
    await message.answer("✏️ Kino nomini yozing:", reply_markup=cancel_keyboard())
    await state.set_state(AddMovieState.waiting_for_name)

@router.message(AddMovieState.waiting_for_name)
async def add_movie_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text.strip())
    await message.answer("📖 Tavsifni kiriting:", reply_markup=cancel_keyboard())
    await state.set_state(AddMovieState.waiting_for_description)

@router.message(AddMovieState.waiting_for_description)
async def add_movie_desc(message: Message, state: FSMContext):
    await state.update_data(description=message.text.strip())
    await message.answer("🎥 Videoni yuboring:", reply_markup=cancel_keyboard())
    await state.set_state(AddMovieState.waiting_for_video)

@router.message(AddMovieState.waiting_for_video)
async def save_movie(message: Message, state: FSMContext):
    video = message.video or message.document
    if not video:
        await message.answer("❌ Bu video emas. Iltimos, video fayl yuboring.", reply_markup=cancel_keyboard())
        return
    data = await state.get_data()
    await db.add_movie(data["code"], data["name"], data["description"], video.file_id)
    is_super = await db.is_super_admin(message.from_user.id)
    await message.answer(f"✅ Kino saqlandi: {data['name']}", reply_markup=admin_panel_keyboard(is_super=is_super))
    await state.clear()

# --- TIZIMLI NAVIGATSIYA ---
@router.callback_query(F.data == "cancel_action")
@router.callback_query(F.data == "admin_panel")
async def back_to_admin(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    is_super = await db.is_super_admin(callback.from_user.id)
    await callback.message.edit_text("🔧 Admin panel", reply_markup=admin_panel_keyboard(is_super=is_super))

@router.callback_query(F.data == "back_home")
async def back_home(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("🏠 Asosiy menyu", reply_markup=main_menu_keyboard())

# --- QIDIRUV (FAQAT TAHRIRLASH JARAYONIDA BO'LMAGANDA) ---
@router.message(SearchState.waiting_for_query)
async def process_search(message: Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state == EditMovieState.waiting_for_new_value:
        return
    query = message.text.strip()
    movies = await db.search_movies_by_name(query)
    is_super = await db.is_super_admin(message.from_user.id)
    if not movies:
        await message.answer("📭 Hech qanday kino topilmadi.", reply_markup=admin_panel_keyboard(is_super=is_super))
    else:
        text = "🔎 **Qidiruv natijalari:**\n\n"
        for m in movies:
            text += f"🎬 {m['name']} (Kod: `{m['code']}`)\n"
        await message.answer(text, reply_markup=admin_panel_keyboard(is_super=is_super), parse_mode="Markdown")
    await state.clear()

# --- KINO O'CHIRISH ---
@router.callback_query(F.data.in_({"edit_movie", "delete_movie"}))
async def list_movies_for_action(callback: CallbackQuery):
    action = "delete" if callback.data == "delete_movie" else "edit"
    movies = await db.get_all_movies(limit=10, offset=0)
    if not movies:
        await callback.answer("❌ Kinolar ro'yxati bo'sh!", show_alert=True)
        return
    text, markup = movie_list_keyboard(movies, 1, action)
    await callback.message.edit_text(text, reply_markup=markup)

@router.callback_query(F.data.startswith("delete_movie_"))
async def delete_movie_handler(callback: CallbackQuery):
    movie_id = callback.data.split("_")[2]
    await callback.message.edit_text(
        "⚠️ Rostan ham ushbu kinoni o'chirmoqchimisiz?", 
        reply_markup=confirm_keyboard(f"confirm_del_{movie_id}")
    )

@router.callback_query(F.data.startswith("confirm_del_"))
async def confirm_delete_handler(callback: CallbackQuery):
    movie_id = callback.data.split("_")[2]
    await db.delete_movie(movie_id)
    is_super = await db.is_super_admin(callback.from_user.id)
    await callback.message.edit_text("✅ Kino muvaffaqiyatli o'chirildi!", reply_markup=admin_panel_keyboard(is_super=is_super))
    await callback.answer()

# --- KINO TAHRIRLASH ---
@router.callback_query(F.data.startswith("edit_movie_"))
async def edit_movie_handler(callback: CallbackQuery, state: FSMContext):
    movie_id = callback.data.split("_")[2]
    await state.update_data(edit_movie_id=movie_id)
    await callback.message.edit_text(
        "✏️ Nimani tahrirlamoqchisiz?",
        reply_markup=edit_field_keyboard()
    )
    await state.set_state(EditMovieState.waiting_for_field)

@router.callback_query(F.data.startswith("edit_field_"))
async def choose_field(callback: CallbackQuery, state: FSMContext):
    field = callback.data.split("_")[2]
    await state.update_data(field=field)
    await callback.message.edit_text(
        f"✏️ Siz {field} qismini tanladingiz. Yangi ma'lumotni kiriting:", 
        reply_markup=cancel_keyboard()
    )
    await state.set_state(EditMovieState.waiting_for_new_value)
    await callback.answer()

@router.callback_query(F.data == "edit_back_to_list")
async def edit_back_to_list(callback: CallbackQuery, state: FSMContext):
    movies = await db.get_all_movies(limit=10, offset=0)
    text, markup = movie_list_keyboard(movies, 1, "edit")
    await callback.message.edit_text(text, reply_markup=markup)
    await state.clear()

# --- ADMIN QO'SHISH (faqat super admin) ---
@router.callback_query(F.data == "add_admin")
async def add_admin_start(callback: CallbackQuery, state: FSMContext):
    if not await db.is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q!", show_alert=True)
        return
    await callback.message.edit_text("👤 Yangi adminning ID raqamini kiriting:", reply_markup=cancel_keyboard())
    await state.set_state(AdminManageState.waiting_for_admin_id)

@router.message(AdminManageState.waiting_for_admin_id)
async def add_admin_process(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❌ Iltimos, faqat raqam (ID) kiriting!", reply_markup=cancel_keyboard())
        return
    success = await db.add_admin(int(message.text), is_super=False)
    if success:
        await message.answer(f"✅ {message.text} ID li foydalanuvchi admin qilindi.", reply_markup=admin_panel_keyboard(is_super=True))
    else:
        await message.answer(f"❌ Xatolik: bu foydalanuvchi allaqachon admin yoki ID noto‘g‘ri.", reply_markup=admin_panel_keyboard(is_super=True))
    await state.clear()

# --- ADMIN O'CHIRISH (faqat super admin) ---
@router.callback_query(F.data == "remove_admin")
async def remove_admin_start(callback: CallbackQuery, state: FSMContext):
    if not await db.is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q!", show_alert=True)
        return
    await callback.message.edit_text("👤 O‘chirmoqchi bo‘lgan adminning ID raqamini kiriting:", reply_markup=cancel_keyboard())
    await state.set_state(RemoveAdminState.waiting_for_admin_id)

@router.message(RemoveAdminState.waiting_for_admin_id)
async def remove_admin_process(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❌ Iltimos, faqat raqam (ID) kiriting!", reply_markup=cancel_keyboard())
        return
    # O‘zini o‘chirishni oldini olish
    if int(message.text) == message.from_user.id:
        await message.answer("❌ Siz o‘zingizni adminlikdan o‘chira olmaysiz!", reply_markup=admin_panel_keyboard(is_super=True))
        await state.clear()
        return
    await db.remove_admin(int(message.text))
    await message.answer(f"✅ {message.text} ID li foydalanuvchi adminlar ro‘yxatidan o‘chirildi.", reply_markup=admin_panel_keyboard(is_super=True))
    await state.clear()