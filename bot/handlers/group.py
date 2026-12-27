"""Menejerlar guruhi: ariza holati, savollarga javob, /id."""
import logging

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from .. import keyboards as kb
from .. import leads, sheets
from ..config import config
from ..db import db
from ..texts import STATUSES, t

log = logging.getLogger(__name__)
router = Router(name="group")


@router.message(Command("id"))
async def show_id(message: Message):
    await message.answer(f"Chat ID: <code>{message.chat.id}</code>\n"
                         f"Sizning ID: <code>{message.from_user.id}</code>")


@router.callback_query(F.data.startswith("st:"))
async def change_status(call: CallbackQuery):
    in_group = call.message.chat.id == config.manager_group_id
    if not in_group and call.from_user.id not in config.admin_ids:
        await call.answer("Ruxsat yo'q", show_alert=True)
        return
    _, lead_id, status = call.data.split(":")
    if status not in STATUSES or not await db.lead(int(lead_id)):
        await call.answer("Ariza topilmadi", show_alert=True)
        return
    await db.set_status(int(lead_id), status, call.from_user.full_name)
    lead = await db.lead(int(lead_id))
    sheets.push(lead)
    try:
        await call.message.edit_text(leads.card(lead), reply_markup=kb.lead_status(lead["id"]))
    except TelegramBadRequest as error:
        log.debug("Kartochka yangilanmadi: %s", error)
    await call.answer(STATUSES[status])


@router.message(F.reply_to_message, F.chat.id == config.manager_group_id)
@router.message(F.reply_to_message, F.chat.type == "private",
                F.from_user.id.in_(config.admin_ids))
async def answer_question(message: Message):
    user_id = await db.question_author(message.reply_to_message.message_id) \
        if _is_bot_chat(message) else None
    if not user_id:
        return
    try:
        lang = await db.get_lang(user_id) or "uz"
        await message.bot.send_message(user_id, t(lang, "reply_from"))
        await message.copy_to(user_id)
        await message.reply("✅ Javob yuborildi")
    except TelegramAPIError as error:
        await message.reply(f"❌ Yuborilmadi: {error.message}", parse_mode=None)


def _is_bot_chat(message: Message) -> bool:
    """Faqat bot xabariga (yoki u nusxalagan xabarga) qilingan reply hisoblanadi."""
    author = message.reply_to_message.from_user
    return bool(author and author.id == message.bot.id)
