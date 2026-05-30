import aiosqlite
from datetime import datetime
from typing import Optional, List, Dict, Any
import logging
import os
from config import DATABASE_PATH

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.db_path = DATABASE_PATH

    async def init_db(self):
        """Create tables if they don't exist"""
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
        
        async with aiosqlite.connect(self.db_path) as db:
            # movies table (view_count qo'shilgan)
            await db.execute('''
                CREATE TABLE IF NOT EXISTS movies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    description TEXT,
                    file_id TEXT NOT NULL,
                    view_count INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            # users table
            await db.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    telegram_id INTEGER UNIQUE NOT NULL,
                    full_name TEXT,
                    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            # admins table with is_super
            await db.execute('''
                CREATE TABLE IF NOT EXISTS admins (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    telegram_id INTEGER UNIQUE NOT NULL,
                    is_super BOOLEAN DEFAULT 0
                )
            ''')
            await db.commit()

    # ---------- Movies ----------
    async def add_movie(self, code: str, name: str, description: str, file_id: str) -> bool:
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute(
                    "INSERT INTO movies (code, name, description, file_id) VALUES (?, ?, ?, ?)",
                    (code, name, description, file_id)
                )
                await db.commit()
                return True
        except aiosqlite.IntegrityError:
            return False

    async def get_movie_by_code(self, code: str) -> Optional[Dict[str, Any]]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT * FROM movies WHERE code = ?", (code,)) as cursor:
                row = await cursor.fetchone()
                if row:
                    return {
                        "id": row[0], "code": row[1], "name": row[2],
                        "description": row[3], "file_id": row[4],
                        "view_count": row[5], "created_at": row[6]
                    }
                return None

    async def get_movie_by_id(self, movie_id: int) -> Optional[Dict[str, Any]]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT * FROM movies WHERE id = ?", (movie_id,)) as cursor:
                row = await cursor.fetchone()
                if row:
                    return {
                        "id": row[0], "code": row[1], "name": row[2],
                        "description": row[3], "file_id": row[4],
                        "view_count": row[5], "created_at": row[6]
                    }
                return None

    async def search_movies_by_name(self, query: str, limit: int = 10, offset: int = 0) -> List[Dict]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT * FROM movies WHERE name LIKE ? LIMIT ? OFFSET ?",
                (f"%{query}%", limit, offset)
            ) as cursor:
                rows = await cursor.fetchall()
                return [{"id": r[0], "code": r[1], "name": r[2], "description": r[3], "file_id": r[4]} for r in rows]

    async def get_all_movies(self, limit: int = 10, offset: int = 0) -> List[Dict]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT * FROM movies ORDER BY id LIMIT ? OFFSET ?", (limit, offset)) as cursor:
                rows = await cursor.fetchall()
                return [{"id": r[0], "code": r[1], "name": r[2], "description": r[3], "file_id": r[4]} for r in rows]

    async def get_movies_count(self) -> int:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT COUNT(*) FROM movies") as cursor:
                count = await cursor.fetchone()
                return count[0]

    async def update_movie_field(self, movie_id: int, field: str, value: str) -> bool:
        allowed = ["code", "name", "description", "file_id"]
        if field not in allowed:
            return False
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(f"UPDATE movies SET {field} = ? WHERE id = ?", (value, movie_id))
            await db.commit()
            return True

    async def delete_movie(self, movie_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM movies WHERE id = ?", (movie_id,))
            await db.commit()
            return True

    async def increment_view_count(self, movie_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE movies SET view_count = view_count + 1 WHERE id = ?", (movie_id,))
            await db.commit()

    # ---------- Users ----------
    async def add_user(self, telegram_id: int, full_name: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT OR IGNORE INTO users (telegram_id, full_name) VALUES (?, ?)",
                (telegram_id, full_name)
            )
            await db.commit()

    async def get_users_count(self) -> int:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT COUNT(*) FROM users") as cursor:
                count = await cursor.fetchone()
                return count[0]

    async def get_all_users(self) -> List[int]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT telegram_id FROM users") as cursor:
                rows = await cursor.fetchall()
                return [row[0] for row in rows]

    # ---------- Admins ----------
    async def add_admin(self, telegram_id: int, is_super: bool = False) -> bool:
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute(
                    "INSERT INTO admins (telegram_id, is_super) VALUES (?, ?)",
                    (telegram_id, is_super)
                )
                await db.commit()
                return True
        except aiosqlite.IntegrityError:
            return False

    async def remove_admin(self, telegram_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM admins WHERE telegram_id = ?", (telegram_id,))
            await db.commit()
            return True

    async def is_admin(self, telegram_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT 1 FROM admins WHERE telegram_id = ?", (telegram_id,)) as cursor:
                return await cursor.fetchone() is not None

    async def is_super_admin(self, telegram_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT is_super FROM admins WHERE telegram_id = ?", (telegram_id,)) as cursor:
                row = await cursor.fetchone()
                return row is not None and row[0] == 1

    async def get_all_admins(self) -> List[Dict]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT telegram_id, is_super FROM admins") as cursor:
                rows = await cursor.fetchall()
                return [{"id": row[0], "is_super": row[1]} for row in rows]