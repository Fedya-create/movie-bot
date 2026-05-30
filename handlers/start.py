from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from database.db import Database
from keyboards.inline import main_menu_keyboard, subscribe_check_keyboard
from config import REQUIRED_CHANNEL
import logging

router = Router()
db = Database()

@router.message(CommandStart())
async def cmd_start(message: Message):
    user_id = message.from_user.id
    full_name = message.from_user.full_name
    await db.add_user(user_id, full_name)
    await message.answer(
        f"🎬 Xush kelibsiz, {full_name}!\n\n"
        "Kino kodini yuboring, men sizga videoni jo‘nataman.",
        reply_markup=main_menu_keyboard()
    )

@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer("💡 Kino kodini yuboring yoki /admin orqali boshqaruv paneliga kiring.")