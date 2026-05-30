import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

admin_ids_raw = os.getenv("ADMIN_IDS", "")
ADMIN_IDS = list(map(int, admin_ids_raw.split(","))) if admin_ids_raw else []

REQUIRED_CHANNEL = os.getenv("REQUIRED_CHANNEL")

# Loyihaning asosiy papkasini aniqlash va bazani aniq o'shatga bog'lash
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "data", "movies.db")


SUPER_ADMIN_IDS = list(map(int, os.getenv("SUPER_ADMIN_IDS", "").split(","))) if os.getenv("SUPER_ADMIN_IDS") else []

