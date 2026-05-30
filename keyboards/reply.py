from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def admin_reply_keyboard():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="/admin")]
    ], resize_keyboard=True)