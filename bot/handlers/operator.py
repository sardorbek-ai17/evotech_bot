"""Operatorga savol yuborish."""
import logging

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from .. import keyboards as kb
from ..config import config
from ..db import db
from ..texts import t
from ..utils import esc, show

log = logging.getLogger(__name__)
router = Router(name="operator")
router.message.filter(F.chat.type == "private")


class Ask(StatesGroup):
    question = State()


@router.callback_query(F.data == "operator")
async def operator(call: CallbackQuery, lang: str):
    rows = [[(t(lang, "b_write"), "ask")]]
    if config.operator_username:
        rows.append([(t(lang, "b_chat"), f"https://t.me/{config.operator_username}")])
    await show(call, t(lang, "operator"), kb.ik(*rows, [(t(lang, "b_home"), "home")]))


@router.callback_query(F.data == "ask")
async def ask(call: CallbackQuery, state: FSMContext, lang: str):
    await state.set_state(Ask.question)
    await show(call, t(lang, "ask_question"), kb.cancel(lang))


@router.message(Ask.question)
async def question(message: Message, state: FSMContext, lang: str):
    await state.clear()
    user = message.from_user
    targets = [config.manager_group_id] if config.manager_group_id else list(config.admin_ids)
    header = (f"❓ <b>Yangi savol</b>\n👤 {esc(user.full_name)} "
              f"{'@' + user.username if user.username else ''}\n"
              "Javob berish uchun shu xabarga yoki pastdagisiga <b>Reply</b> qiling.")
    delivered = False
    for chat_id in targets:
        try:
            head = await message.bot.send_message(chat_id, header)
            await db.save_question(head.message_id, user.id)
            copy = await message.copy_to(chat_id)
            await db.save_question(copy.message_id, user.id)
            delivered = True
        except TelegramAPIError as error:
            log.error("Savol %s ga yuborilmadi: %s", chat_id, error)
    key = "question_sent" if delivered else "question_failed"
    await message.answer(t(lang, key), reply_markup=kb.home(lang))
