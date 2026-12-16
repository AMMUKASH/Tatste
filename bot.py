import asyncio
import os
from aiohttp import web
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

BOT_TOKEN = os.getenv("BOT_TOKEN", "9030431356:AAHAjZwnTwU0Evgj8oiGKwkt1gRkjHpemVo")
PORT = int(os.getenv("PORT", "8080"))
START_IMAGE = os.getenv("START_IMAGE", "https://files.catbox.moe/27i8mt.jpg")
UPDATE_URL = os.getenv("UPDATE_URL", "https://t.me/NovaBot_Update")
SUPPORT_URL = os.getenv("SUPPORT_URL", "https://t.me/+C7gu3hgdX3ljNTZh")
OWNER_HANDLE = os.getenv("OWNER_HANDLE", "@CoderNova")

raw_owner_id = os.getenv("OWNER_ID", "").strip()
OWNER_ID = int(raw_owner_id) if raw_owner_id.isdigit() else 0

START_CAPTION = (
    "✨ ᴜꜱᴇʀ ɪᴅ ʙᴏᴛ ✨\n\n"
    "> ʜᴇʟʟᴏ {name}! ɪ ᴄᴀɴ ꜰᴇᴛᴄʜ ʏᴏᴜʀ ᴛᴇʟᴇɢʀᴀᴍ ᴜꜱᴇʀ ɪᴅ, ᴄʜᴀᴛ ɪᴅ, ᴀɴᴅ ᴀᴄᴄᴏᴜɴᴛ ᴅᴇᴛᴀɪʟꜱ ɪɴꜱᴛᴀɴᴛʟʏ.\n\n"
    "📌 ᴄᴏᴍᴍᴀɴᴅꜱ:\n"
    "• /start — ᴄʜᴇᴄᴋ ʙᴏᴛ ꜱᴛᴀᴛᴜꜱ\n"
    "• /id — ɢᴇᴛ ᴜꜱᴇʀ & ᴄʜᴀᴛ ɪᴅ\n"
    "• /info — ᴠɪᴇᴡ ᴘʀᴏꜰɪʟᴇ ᴅᴇᴛᴀɪʟꜱ\n\n"
    "👑 ᴏᴡɴᴇʀ: {owner}\n"
    "⚡ ᴘᴏᴡᴇʀᴇᴅ ʙʏ ɴᴏᴠᴀ"
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return

    user = update.effective_user
    display_name = user.first_name if user and user.first_name else "ᴜꜱᴇʀ"
    caption = START_CAPTION.format(name=display_name, owner=OWNER_HANDLE)

    owner_url = f"https://t.me/{OWNER_HANDLE.lstrip('@')}" if OWNER_HANDLE.startswith("@") else SUPPORT_URL

    keyboard = InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("ᴜꜱᴇʀ ɪᴅ: ᴄʟɪᴄᴋ ꜰᴏʀ ɪɴꜰᴏ", callback_data="id_info")],
            [
                InlineKeyboardButton("ᴜᴘᴅᴀᴛᴇ", url=UPDATE_URL),
                InlineKeyboardButton("ꜱᴜᴘᴘᴏʀᴛ", url=SUPPORT_URL),
            ],
            [InlineKeyboardButton("ᴏᴡɴᴇʀ", url=owner_url)],
        ]
    )

    if START_IMAGE.startswith("http"):
        await update.message.reply_photo(
            photo=START_IMAGE,
            caption=caption,
            reply_markup=keyboard,
        )
    else:
        await update.message.reply_text(
            text=caption,
            reply_markup=keyboard,
        )


async def health_check(request: web.Request) -> web.Response:
    return web.Response(text="Bot is alive")


async def start_web_server() -> web.AppRunner:
    app = web.Application()
    app.router.add_get("/", health_check)
    app.router.add_get("/health", health_check)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    return runner


async def run_all() -> None:
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN environment variable is missing.")

    web_runner = await start_web_server()
    tg_app = ApplicationBuilder().token(BOT_TOKEN).build()
    tg_app.add_handler(CommandHandler("start", start))

    await tg_app.initialize()
    await tg_app.start()
    await tg_app.updater.start_polling(drop_pending_updates=True)

    try:
        while True:
            await asyncio.sleep(3600)
    finally:
        await tg_app.updater.stop()
        await tg_app.stop()
        await tg_app.shutdown()
        await web_runner.cleanup()


if __name__ == "__main__":
    asyncio.run(run_all())
