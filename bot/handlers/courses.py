"""Kurslar katalogi, demo dars va kasb tanlash testi."""
from collections import Counter

from aiogram import F, Router
from aiogram.types import CallbackQuery

from .. import keyboards as kb
from ..db import COURSE_FIELDS, db
from ..texts import QUIZ, t
from ..utils import esc, require_subscription, show

router = Router(name="courses")


@router.callback_query(F.data == "courses")
async def catalog(call: CallbackQuery, lang: str):
    courses = await db.courses()
    rows = [[(c[f"title_{lang}"], f"course:{c['id']}")] for c in courses]
    text = t(lang, "courses") if courses else t(lang, "no_courses")
    await show(call, text, kb.ik(*rows, [(t(lang, "b_home"), "home")]))


@router.callback_query(F.data.startswith("course:"))
async def course_card(call: CallbackQuery, lang: str):
    course = await db.course(int(call.data.split(":")[1]))
    if not course or not course["active"]:
        await call.answer(t(lang, "not_found"), show_alert=True)
        return
    await db.add_interest(call.from_user.id, course["id"])
    fields = {f: course[f"{f}_{lang}"] for f in COURSE_FIELDS}
    fields["title"] = esc(fields["title"])
    text = t(lang, "card").format(**fields)
    await show(call, text, kb.ik(
        [(t(lang, "b_apply"), f"apply:{course['id']}")],
        [(t(lang, "b_syllabus"), f"syl:{course['id']}")],
        [(t(lang, "b_back"), "courses"), (t(lang, "b_home"), "home")]))


@router.callback_query(F.data.startswith("syl:"))
async def syllabus(call: CallbackQuery, lang: str):
    course = await db.course(int(call.data.split(":")[1]))
    if not course or not course["syllabus_file_id"]:
        await call.answer(t(lang, "no_syllabus"), show_alert=True)
        return
    if not await require_subscription(call, lang):
        return
    await call.message.answer_document(
        course["syllabus_file_id"], caption=course[f"title_{lang}"], parse_mode=None)
    await call.answer()


@router.callback_query(F.data == "trial")
async def trial(call: CallbackQuery, lang: str):
    text = f"{await db.get_setting(f'trial_{lang}')}\n\n{t(lang, 'trial_menu')}"
    await show(call, text, kb.ik(
        [(t(lang, "b_open_lesson"), "openlesson")],
        [(t(lang, "b_demo"), "demo")],
        [(t(lang, "b_quiz"), "quiz:")],
        [(t(lang, "b_home"), "home")]))


@router.callback_query(F.data == "demo")
async def demo(call: CallbackQuery, lang: str):
    chat_id = await db.get_setting("demo_chat")
    message_id = await db.get_setting("demo_msg")
    if not chat_id:
        await call.answer(t(lang, "no_demo"), show_alert=True)
        return
    if not await require_subscription(call, lang):
        return
    await call.bot.copy_message(call.from_user.id, int(chat_id), int(message_id))
    await call.answer()


@router.callback_query(F.data.startswith("quiz:"))
async def quiz(call: CallbackQuery, lang: str):
    # javoblar callback ichida saqlanadi: "quiz:021"
    answers = call.data.split(":")[1]
    step = len(answers)
    if step < len(QUIZ):
        question = QUIZ[step]
        index = 1 if lang == "uz" else 2
        rows = [[(option[index], f"quiz:{answers}{i}")] for i, option in enumerate(question["a"])]
        await show(call, f"🧭 {step + 1}/{len(QUIZ)}. <b>{question[lang]}</b>",
                   kb.ik(*rows, [(t(lang, "b_home"), "home")]))
        return
    scores = Counter(QUIZ[i]["a"][int(a)][0] for i, a in enumerate(answers))
    courses = await db.courses()
    # ball bo'yicha tartiblab, kursi mavjud birinchi yo'nalishni tanlaymiz
    for track, _ in scores.most_common():
        match = next((c for c in courses if c["track"] == track), None)
        if match:
            await db.add_interest(call.from_user.id, match["id"])
            await show(call, t(lang, "quiz_result").format(title=esc(match[f"title_{lang}"])), kb.ik(
                [(match[f"title_{lang}"], f"course:{match['id']}")],
                [(t(lang, "b_apply"), f"apply:{match['id']}")],
                [(t(lang, "b_home"), "home")]))
            return
    await show(call, t(lang, "quiz_none"), kb.home(lang))
