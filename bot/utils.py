"""Yordamchi funksiyalar va middleware."""
import logging
from html import escape

from aiogram import BaseMiddleware, Bot
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest
from aiogram.types import CallbackQuery, InlineKeyboardMarkup

from .db import db
from .keyboards import ik
from .texts import t

log = logging.getLogger(__name__)


class UserMiddleware(BaseMiddleware):
    """Shaxsiy chatdagi foydalanuvchini bazaga yozadi va tilini uzatadi."""

    async def __call__(self, handler, event, data):
        user = data.get("event_from_user")
        chat = data.get("event_chat")
        lang = None
        if user and chat and chat.type == "private":
            await db.upsert_user(user.id, user.username, user.full_name)
            lang = await db.get_lang(user.id)
        data["lang"] = lang or "uz"
        return await handler(event, data)


async def show(call: CallbackQuery, text: str, kb: InlineKeyboardMarkup | None = None) -> None:
    """Joriy xabarni tahrirlaydi; imkoni bo'lmasa yangisini yuboradi."""
    try:
        await call.message.edit_text(text, reply_markup=kb, disable_web_page_preview=True)
    except TelegramBadRequest as error:
        if "message is not modified" not in str(error):
            await call.message.answer(text, reply_markup=kb, disable_web_page_preview=True)
    await call.answer()


async def subscribed(bot: Bot, user_id: int) -> bool:
    """Majburiy obuna o'chiq bo'lsa yoki a'zo bo'lsa True."""
    channel = await db.get_setting("channel_id")
    if not channel or await db.get_setting("sub_on") != "1":
        return True
    try:
        member = await bot.get_chat_member(int(channel), user_id)
    except TelegramAPIError as error:
        # sozlama xatosi foydalanuvchini bloklab qo'ymasin
        log.warning("Obunani tekshirib bo'lmadi: %s", error)
        return True
    if member.status == "restricted":
        return member.is_member
    return member.status in ("creator", "administrator", "member")


async def require_subscription(call: CallbackQuery, lang: str) -> bool:
    if await subscribed(call.bot, call.from_user.id):
        return True
    link = await db.get_setting("channel_link")
    rows = [[(t(lang, "b_sub"), link)]] if link else []
    rows.append([(t(lang, "b_check"), "checksub")])
    await call.message.answer(t(lang, "need_sub"), reply_markup=ik(*rows))
    await call.answer()
    return False


def esc(value) -> str:
    return escape(str(value or "—"))
