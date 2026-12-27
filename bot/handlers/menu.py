"""Start, til, bosh sahifa, ma'lumot sahifalari, FAQ."""
from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from .. import keyboards as kb
from ..db import db
from ..texts import T, t
from ..utils import esc, show, subscribed

router = Router(name="menu")
router.message.filter(F.chat.type == "private")

CANCEL_TEXTS = {T["uz"]["b_cancel"], T["ru"]["b_cancel"]}


async def home_text(lang: str) -> str:
    return f"{await db.get_setting(f'about_{lang}')}\n\n{t(lang, 'menu')}"


@router.message(CommandStart())
async def start(message: Message, state: FSMContext, lang: str):
    await state.clear()
    if await db.get_lang(message.from_user.id) is None:
        await message.answer("Tilni tanlang / Выберите язык:", reply_markup=kb.languages())
        return
    await message.answer(await home_text(lang), reply_markup=kb.main_menu(lang))


@router.message(Command("cancel"))
@router.message(F.text.in_(CANCEL_TEXTS))
async def cancel(message: Message, state: FSMContext, lang: str):
    await state.clear()
    await message.answer(t(lang, "cancelled"), reply_markup=ReplyKeyboardRemove())
    await message.answer(t(lang, "menu"), reply_markup=kb.main_menu(lang))


@router.callback_query(F.data == "home")
async def home(call: CallbackQuery, state: FSMContext, lang: str):
    await state.clear()
    await show(call, await home_text(lang), kb.main_menu(lang))


@router.callback_query(F.data == "lang")
async def choose_language(call: CallbackQuery):
    await show(call, "Tilni tanlang / Выберите язык:", kb.languages())


@router.callback_query(F.data.in_({"lang:uz", "lang:ru"}))
async def set_language(call: CallbackQuery):
    lang = call.data.split(":")[1]
    await db.set_lang(call.from_user.id, lang)
    await show(call, await home_text(lang), kb.main_menu(lang))


@router.callback_query(F.data.startswith("page:"))
async def page(call: CallbackQuery, lang: str):
    name = call.data.split(":")[1]
    await show(call, await db.get_setting(f"{name}_{lang}", t(lang, "not_found")), kb.home(lang))


@router.callback_query(F.data == "faq")
async def faq_list(call: CallbackQuery, lang: str):
    rows = [[(item[f"q_{lang}"][:60], f"faq:{item['id']}")] for item in await db.faq()]
    await show(call, t(lang, "faq"), kb.ik(*rows, [(t(lang, "b_home"), "home")]))


@router.callback_query(F.data.startswith("faq:"))
async def faq_answer(call: CallbackQuery, lang: str):
    item = await db.faq_item(int(call.data.split(":")[1]))
    text = f"<b>{esc(item[f'q_{lang}'])}</b>\n\n{item[f'a_{lang}']}" if item else t(lang, "not_found")
    await show(call, text, kb.ik([(t(lang, "b_back"), "faq")], [(t(lang, "b_home"), "home")]))


@router.callback_query(F.data == "checksub")
async def check_subscription(call: CallbackQuery, lang: str):
    if await subscribed(call.bot, call.from_user.id):
        await show(call, t(lang, "sub_ok"), kb.home(lang))
    else:
        await call.answer(t(lang, "not_sub"), show_alert=True)
