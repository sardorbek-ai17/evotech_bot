"""Lid formasi: ism -> telefon -> kurs -> vaqt."""
import re

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from .. import keyboards as kb
from .. import leads
from ..db import db
from ..texts import SLOTS, t
from ..utils import show

router = Router(name="register")
router.message.filter(F.chat.type == "private")

PHONE_RE = re.compile(r"^\+?\d{9,15}$")


class Form(StatesGroup):
    name = State()
    phone = State()
    course = State()
    time = State()


async def _begin(call: CallbackQuery, state: FSMContext, lang: str, kind: str,
                 course_id: int | None):
    await state.clear()
    await state.set_state(Form.name)
    await state.update_data(kind=kind, course_id=course_id)
    await show(call, t(lang, "ask_name"), kb.cancel(lang))


@router.callback_query(F.data.startswith("apply:"))
async def apply(call: CallbackQuery, state: FSMContext, lang: str):
    course_id = int(call.data.split(":")[1]) or None
    await _begin(call, state, lang, "course", course_id)


@router.callback_query(F.data == "openlesson")
async def open_lesson(call: CallbackQuery, state: FSMContext, lang: str):
    await _begin(call, state, lang, "trial", None)


@router.message(Form.name)
async def got_name(message: Message, state: FSMContext, lang: str):
    name = " ".join((message.text or "").split())
    if not 3 <= len(name) <= 60 or name.startswith("/"):
        await message.answer(t(lang, "bad_name"))
        return
    await state.update_data(name=name)
    await state.set_state(Form.phone)
    await message.answer(t(lang, "ask_phone"), reply_markup=kb.phone(lang))


@router.message(Form.phone)
async def got_phone(message: Message, state: FSMContext, lang: str):
    if message.contact:
        if message.contact.user_id != message.from_user.id:
            await message.answer(t(lang, "foreign_contact"))
            return
        number = message.contact.phone_number
    else:
        number = re.sub(r"[\s()\-]", "", message.text or "")
        if not PHONE_RE.match(number):
            await message.answer(t(lang, "bad_phone"))
            return
    await state.update_data(phone="+" + number.lstrip("+"))
    await message.answer(t(lang, "phone_ok"), reply_markup=ReplyKeyboardRemove())

    data = await state.get_data()
    if data["kind"] == "trial":
        await _finish(message, state, lang, message.from_user)
    elif data["course_id"]:
        await state.set_state(Form.time)
        await message.answer(t(lang, "ask_time"), reply_markup=kb.time_slots(lang))
    else:
        await state.set_state(Form.course)
        rows = [[(c[f"title_{lang}"], f"pick:{c['id']}")] for c in await db.courses()]
        await message.answer(t(lang, "ask_course"),
                             reply_markup=kb.ik(*rows, [(t(lang, "b_cancel"), "home")]))


@router.callback_query(Form.course, F.data.startswith("pick:"))
async def got_course(call: CallbackQuery, state: FSMContext, lang: str):
    await state.update_data(course_id=int(call.data.split(":")[1]))
    await state.set_state(Form.time)
    await show(call, t(lang, "ask_time"), kb.time_slots(lang))


@router.callback_query(Form.time, F.data.startswith("slot:"))
async def got_time(call: CallbackQuery, state: FSMContext, lang: str):
    slot = call.data.split(":")[1]
    if slot not in SLOTS:
        return
    await state.update_data(time_slot=slot)
    await call.answer()
    await call.message.edit_reply_markup(reply_markup=None)
    await _finish(call.message, state, lang, call.from_user)


async def _finish(message: Message, state: FSMContext, lang: str, user):
    data = await state.get_data()
    await state.clear()
    course = await db.course(data["course_id"]) if data.get("course_id") else None
    if data["kind"] == "course" and not course:
        await message.answer(t(lang, "not_found"), reply_markup=kb.home(lang))
        return
    course_id = course["id"] if course else None
    if course_id:
        await db.add_interest(user.id, course_id)
    if await db.has_open_lead(user.id, data["kind"], course_id):
        await message.answer(t(lang, "duplicate"), reply_markup=kb.home(lang))
        return
    lead_id = await db.add_lead(
        user_id=user.id, username=user.username, name=data["name"], phone=data["phone"],
        kind=data["kind"], course_id=course_id,
        course_title=course["title_uz"] if course else None,
        time_slot=data.get("time_slot"))
    await message.answer(t(lang, "done").format(id=lead_id), reply_markup=kb.home(lang))
    await leads.publish(message.bot, await db.lead(lead_id))
