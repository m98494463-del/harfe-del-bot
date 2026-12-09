import logging
import os
import sqlite3
from pathlib import Path

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

TOKEN = os.environ.get("BOT_TOKEN")
DB_PATH = os.environ.get("DB_PATH", "data/harfe_del.sqlite3")


def init_db() -> None:
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS starts (
                user_id INTEGER PRIMARY KEY,
                count INTEGER NOT NULL DEFAULT 0
            )
            """
        )


def increment_count(user_id: int) -> int:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO starts (user_id, count) VALUES (?, 1)
            ON CONFLICT(user_id) DO UPDATE SET count = count + 1
            """,
            (user_id,),
        )
        row = conn.execute(
            "SELECT count FROM starts WHERE user_id = ?", (user_id,)
        ).fetchone()
        return int(row[0])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_user is None or update.effective_message is None:
        return

    count = increment_count(update.effective_user.id)
    many = " ".join(["خیلی"] * count)

    message = (
        "شبنم، هر بار که استارت بزنی، یه خیلی به دوستت دارم اضافه می‌شه. "
        "شاید نتونم همه‌چیز رو جبران کنم، ولی می‌خوام بدونی چقدر برام عزیزی. ❤️\n\n"
        f"{many} دوستت دارم ❤️"
    )
    await update.effective_message.reply_text(message)


def main() -> None:
    if not TOKEN:
        raise RuntimeError("متغیر محیطی BOT_TOKEN تنظیم نشده است.")

    init_db()
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    logger.info("حرف دل is running.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
