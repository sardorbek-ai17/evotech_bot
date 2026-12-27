"""Evo Tech Academy boti — ishga tushirish: python main.py"""
import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand, CallbackQuery, ErrorEvent, Message

from bot import keyboards as kb
from bot.config import config
from bot.db import db
from bot.handlers import admin, content, courses, group, menu, operator, register
from bot.texts import t
from bot.utils import UserMiddleware

log = logging.getLogger("evotech")

# hech bir handler ushlamagan xabar va eskirgan tugmalar
fallback = Router(name="fallback")


@fallback.message(F.chat.type == "private")
async def unknown_message(message: Message, lang: str):
    await message.answer(t(lang, "fallback"), reply_markup=kb.main_menu(lang))


@fallback.callback_query()
async def stale_button(call: CallbackQuery, lang: str):
    await call.answer(t(lang, "fallback"))


async def on_error(event: ErrorEvent) -> None:
    log.error("Xatolik", exc_info=event.exception)


def build_dispatcher() -> Dispatcher:
    dp = Dispatcher(storage=MemoryStorage())
    dp.update.middleware(UserMiddleware())
    # tartib muhim: menu (/start, bekor qilish) eng oldin, fallback eng oxirida
    dp.include_routers(menu.router, admin.router, content.router, group.router,
                       courses.router, register.router, operator.router, fallback)
    dp.errors.register(on_error)
    return dp


async def main() -> None:
    if not config.bot_token:
        sys.exit("BOT_TOKEN yo'q. .env.example dan .env yarating va to'ldiring.")
    if not config.admin_ids:
        log.warning("ADMIN_IDS bo'sh: /admin ishlamaydi. Botga /id yozib ID oling.")
    if not config.manager_group_id:
        log.warning("MANAGER_GROUP_ID bo'sh: arizalar adminlarga shaxsiy yuboriladi.")

    await db.connect(config.db_path)
    bot = Bot(config.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    try:
        await bot.set_my_commands([BotCommand(command="start", description="Bosh sahifa"),
                                   BotCommand(command="cancel", description="Bekor qilish")])
        await build_dispatcher().start_polling(bot)
    finally:
        await db.close()
        await bot.session.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
