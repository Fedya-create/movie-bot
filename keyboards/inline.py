from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔍 Kino qidirish", callback_data="search_movie")],
        [InlineKeyboardButton(text="👤 Admin panel", callback_data="admin_panel")]
    ])

def admin_panel_keyboard(is_super: bool = False):
    rows = [
        [InlineKeyboardButton(text="➕ Kino qo‘shish", callback_data="add_movie")],
        [InlineKeyboardButton(text="✏️ Kino tahrirlash", callback_data="edit_movie")],
        [InlineKeyboardButton(text="❌ Kino o‘chirish", callback_data="delete_movie")],
        [InlineKeyboardButton(text="📊 Statistika", callback_data="stats")],
        [InlineKeyboardButton(text="📢 Reklama", callback_data="broadcast")],
        [InlineKeyboardButton(text="🔍 Kino qidirish", callback_data="admin_search")],
        [InlineKeyboardButton(text="🏠 Bosh sahifa", callback_data="back_home")]
    ]
    if is_super:
        rows.insert(5, [InlineKeyboardButton(text="👥 Adminlarni boshqarish", callback_data="manage_admins")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def back_home_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="back_home")]
    ])

def search_results_keyboard(movies):
    kb = []
    for m in movies:
        kb.append([InlineKeyboardButton(text=m['name'], callback_data=f"send_movie_{m['id']}")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

def movie_list_keyboard(movies, page, total_pages, action):
    keyboard = []
    for movie in movies:
        if action == 'edit':
            text = f"✏️ {movie['name']}"
            callback = f"edit_movie_{movie['id']}"
        elif action == 'delete':
            text = f"🗑 {movie['name']}"
            callback = f"delete_movie_{movie['id']}"
        else:
            text = f"🎬 {movie['name']}"
            callback = f"get_movie_{movie['id']}"
        keyboard.append([InlineKeyboardButton(text=text, callback_data=callback)])
    
    nav_row = []
    if page > 1:
        nav_row.append(InlineKeyboardButton(text="◀️ Oldingi", callback_data=f"movies_page_{page-1}_{action}"))
    nav_row.append(InlineKeyboardButton(text=f"{page}/{total_pages}", callback_data="ignore"))
    if page < total_pages:
        nav_row.append(InlineKeyboardButton(text="Keyingi ▶️", callback_data=f"movies_page_{page+1}_{action}"))
    if nav_row:
        keyboard.append(nav_row)
    
    if action in ('edit', 'delete'):
        keyboard.append([InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_panel")])
    else:
        keyboard.append([InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_home")])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

# 🔥 QO'SHILDI: pagination_keyboard (movies.py da ishlatiladi)
def pagination_keyboard(movies, page, total_pages):
    keyboard = []
    for movie in movies:
        keyboard.append([InlineKeyboardButton(
            text=f"🎬 {movie['name']}",
            callback_data=f"get_movie_{movie['id']}"
        )])
    
    nav_buttons = []
    if page > 1:
        nav_buttons.append(InlineKeyboardButton(text="◀️ Oldingi", callback_data=f"page_{page-1}"))
    nav_buttons.append(InlineKeyboardButton(text=f"{page}/{total_pages}", callback_data="ignore"))
    if page < total_pages:
        nav_buttons.append(InlineKeyboardButton(text="Keyingi ▶️", callback_data=f"page_{page+1}"))
    if nav_buttons:
        keyboard.append(nav_buttons)
    
    keyboard.append([InlineKeyboardButton(text="🏠 Bosh sahifa", callback_data="back_home")])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def confirm_keyboard(callback_data):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Ha", callback_data=callback_data),
         InlineKeyboardButton(text="❌ Yo‘q", callback_data="admin_panel")]
    ])

def admin_list_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Admin qo‘shish", callback_data="add_admin")],
        [InlineKeyboardButton(text="➖ Admin o‘chirish", callback_data="remove_admin")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_panel")]
    ])

def subscribe_check_keyboard(channel_url):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Obuna bo‘ldim", callback_data="check_subscribe")],
        [InlineKeyboardButton(text="📢 Kanalga o‘tish", url=channel_url)]
    ])

def cancel_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_action")]
    ])

def edit_field_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Nomini o'zgartirish", callback_data="edit_field_name")],
        [InlineKeyboardButton(text="📖 Tavsifni o'zgartirish", callback_data="edit_field_description")],
        [InlineKeyboardButton(text="🎥 Videoni o'zgartirish", callback_data="edit_field_file_id")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="edit_back_to_list")]
    ])