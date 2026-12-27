"""Admin: kurslar, FAQ, sahifa matnlari va demo darsni tahrirlash."""
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from .. import keyboards as kb
from ..config import config
from ..db import COURSE_FIELDS, db
from ..utils import esc, show
from .admin import BACK, menu

router = Router(name="content")
router.message.filter(F.chat.type == "private", F.from_user.id.in_(config.admin_ids))
router.callback_query.filter(F.from_user.id.in_(config.admin_ids))

FIELD_NAMES = {"title": "Nomi", "desc": "Tavsif", "duration": "Davomiylik",
               "lessons": "Haftalik darslar", "audience": "Kimlar uchun", "prereq": "Talablar"}
PAGE_NAMES = {"about": "Tanishtiruv", "prices": "Narxlar", "portfolio": "Natijalar",
              "contacts": "Aloqa", "trial": "Ochiq dars"}
TRACKS = {"backend": "Backend", "frontend": "Frontend", "design": "Dizayn", "other": "Boshqa"}
FAQ_PROMPTS = ["Savol (o'zbekcha):", "Javob (o'zbekcha):",
               "Savol (ruscha):", "Javob (ruscha):"]


class Edit(StatesGroup):
    course_field = State()
    syllabus = State()
    page = State()
    demo = State()
    new_title_uz = State()
    new_title_ru = State()
    faq = State()


def value_of(message: Message, plain: bool) -> str | None:
    """Tugmada ko'rinadigan matn oddiy, qolganlari formatlash (HTML) bilan saqlanadi."""
    if not message.text or message.text.startswith("/"):
        return None
    if plain:
        return " ".join(message.text.split())[:60]
    return message.html_text if len(message.text) <= 3000 else None


# ---------- kurslar ----------
@router.callback_query(F.data == "cm:courses")
async def courses(call: CallbackQuery, state: FSMContext):
    await state.clear()
    rows = [[(f"{'✅' if c['active'] else '🚫'} {c['title_uz']}", f"cm:c:{c['id']}")]
            for c in await db.courses(False)]
    await show(call, "📚 <b>Kurslar</b>", kb.ik(*rows, [("➕ Yangi kurs", "cm:new")], BACK))


async def course_view(course_id: int):
    c = await db.course(course_id)
    lines = [f"📘 <b>{esc(c['title_uz'])}</b> — {'ko‘rinadi' if c['active'] else 'yashirin'}",
             f"Syllabus: {'yuklangan' if c['syllabus_file_id'] else 'yo‘q'}"]
    for field in COURSE_FIELDS[1:]:
        lines.append(f"\n<b>{FIELD_NAMES[field]}</b>\n🇺🇿 {c[f'{field}_uz']}\n🇷🇺 {c[f'{field}_ru']}")
    rows = [[(f"{FIELD_NAMES[f]} 🇺🇿", f"cm:f:{course_id}:{f}_uz"),
             (f"{FIELD_NAMES[f]} 🇷🇺", f"cm:f:{course_id}:{f}_ru")] for f in COURSE_FIELDS]
    rows.append([("📄 Syllabus yuklash", f"cm:s:{course_id}")])
    rows.append([("🚫 Yashirish" if c["active"] else "✅ Ko'rsatish", f"cm:t:{course_id}")])
    rows.append([("⬅️ Kurslar", "cm:courses")])
    return "\n".join(lines), kb.ik(*rows)


@router.callback_query(F.data.startswith("cm:c:"))
async def course(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await show(call, *await course_view(int(call.data.split(":")[2])))


@router.callback_query(F.data.startswith("cm:t:"))
async def toggle_course(call: CallbackQuery):
    course_id = int(call.data.split(":")[2])
    current = await db.course(course_id)
    await db.update_course(course_id, "active", 0 if current["active"] else 1)
    await show(call, *await course_view(course_id))


@router.callback_query(F.data.startswith("cm:f:"))
async def edit_field(call: CallbackQuery, state: FSMContext):
    _, _, course_id, column = call.data.split(":")
    await state.set_state(Edit.course_field)
    await state.update_data(course_id=int(course_id), column=column)
    await show(call, "Yangi qiymatni yuboring:", kb.ik([("✖️ Bekor", f"cm:c:{course_id}")]))


@router.message(Edit.course_field)
async def save_field(message: Message, state: FSMContext):
    data = await state.get_data()
    value = value_of(message, plain=data["column"].startswith("title"))
    if value is None or len(value) > 300:
        await message.answer("Matn yuboring (ko'pi bilan 300 belgi).")
        return
    await db.update_course(data["course_id"], data["column"], value)
    await state.clear()
    text, markup = await course_view(data["course_id"])
    await message.answer(text, reply_markup=markup)


@router.callback_query(F.data.startswith("cm:s:"))
async def ask_syllabus(call: CallbackQuery, state: FSMContext):
    course_id = int(call.data.split(":")[2])
    await state.set_state(Edit.syllabus)
    await state.update_data(course_id=course_id)
    await show(call, "Syllabus faylini (PDF) yuboring:",
               kb.ik([("✖️ Bekor", f"cm:c:{course_id}")]))


@router.message(Edit.syllabus)
async def save_syllabus(message: Message, state: FSMContext):
    if not message.document:
        await message.answer("Faylni hujjat sifatida yuboring.")
        return
    data = await state.get_data()
    await db.update_course(data["course_id"], "syllabus_file_id", message.document.file_id)
    await state.clear()
    await message.answer("✅ Saqlandi", reply_markup=menu())


@router.callback_query(F.data == "cm:new")
async def new_course(call: CallbackQuery, state: FSMContext):
    await state.set_state(Edit.new_title_uz)
    await show(call, "Yangi kurs nomi (o'zbekcha):", kb.ik(BACK))


@router.message(Edit.new_title_uz)
async def new_title_uz(message: Message, state: FSMContext):
    title = value_of(message, plain=True)
    if not title:
        await message.answer("Matn yuboring.")
        return
    await state.update_data(title_uz=title)
    await state.set_state(Edit.new_title_ru)
    await message.answer("Kurs nomi (ruscha):", reply_markup=kb.ik(BACK))


@router.message(Edit.new_title_ru)
async def new_title_ru(message: Message, state: FSMContext):
    title = value_of(message, plain=True)
    if not title:
        await message.answer("Matn yuboring.")
        return
    await state.update_data(title_ru=title)
    rows = [[(name, f"cm:track:{key}")] for key, name in TRACKS.items()]
    await message.answer("Yo'nalish (kasb testi uchun):", reply_markup=kb.ik(*rows, BACK))


@router.callback_query(Edit.new_title_ru, F.data.startswith("cm:track:"))
async def new_track(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    if "title_ru" not in data:
        await call.answer("Avval ruscha nomini yozing", show_alert=True)
        return
    course_id = await db.add_course(data["title_uz"], data["title_ru"], call.data.split(":")[2])
    await state.clear()
    await show(call, *await course_view(course_id))


# ---------- FAQ ----------
@router.callback_query(F.data == "cm:faq")
async def faq(call: CallbackQuery, state: FSMContext):
    await state.clear()
    rows = [[(f"🗑 {x['q_uz'][:45]}", f"cm:del:{x['id']}")] for x in await db.faq()]
    await show(call, "❓ O'chirish uchun savol ustiga bosing:",
               kb.ik(*rows, [("➕ Savol qo'shish", "cm:faqnew")], BACK))


@router.callback_query(F.data.startswith("cm:del:"))
async def faq_delete_ask(call: CallbackQuery):
    faq_id = call.data.split(":")[2]
    await show(call, "Rostdan ham o'chirilsinmi?",
               kb.ik([("🗑 Ha", f"cm:delok:{faq_id}"), ("Yo'q", "cm:faq")]))


@router.callback_query(F.data.startswith("cm:delok:"))
async def faq_delete(call: CallbackQuery, state: FSMContext):
    await db.delete_faq(int(call.data.split(":")[2]))
    await faq(call, state)


@router.callback_query(F.data == "cm:faqnew")
async def faq_new(call: CallbackQuery, state: FSMContext):
    await state.set_state(Edit.faq)
    await state.update_data(parts=[])
    await show(call, FAQ_PROMPTS[0], kb.ik(BACK))


@router.message(Edit.faq)
async def faq_part(message: Message, state: FSMContext):
    parts = (await state.get_data())["parts"]
    is_question = len(parts) % 2 == 0  # savol tugmada ko'rinadi
    value = value_of(message, plain=is_question)
    if not value:
        await message.answer("Matn yuboring.")
        return
    parts.append(value)
    if len(parts) < len(FAQ_PROMPTS):
        await state.update_data(parts=parts)
        await message.answer(FAQ_PROMPTS[len(parts)], reply_markup=kb.ik(BACK))
        return
    await db.add_faq(*parts)
    await state.clear()
    await message.answer("✅ Qo'shildi", reply_markup=menu())


# ---------- sahifa matnlari ----------
@router.callback_query(F.data == "cm:pages")
async def pages(call: CallbackQuery, state: FSMContext):
    await state.clear()
    rows = [[(f"{name} 🇺🇿", f"cm:p:{key}_uz"), (f"{name} 🇷🇺", f"cm:p:{key}_ru")]
            for key, name in PAGE_NAMES.items()]
    await show(call, "📝 Qaysi matnni o'zgartiramiz?", kb.ik(*rows, BACK))


@router.callback_query(F.data.startswith("cm:p:"))
async def edit_page(call: CallbackQuery, state: FSMContext):
    key = call.data.split(":")[2]
    await state.set_state(Edit.page)
    await state.update_data(key=key)
    current = await db.get_setting(key)
    await show(call, f"Hozirgi matn:\n\n{current}", kb.ik([("✖️ Bekor", "cm:pages")]))
    await call.message.answer("Yangi matnni yuboring (havola va formatlash saqlanadi):")


@router.message(Edit.page)
async def save_page(message: Message, state: FSMContext):
    value = value_of(message, plain=False)
    if not value:
        await message.answer("Matn yuboring (ko'pi bilan 3000 belgi).")
        return
    await db.set_setting((await state.get_data())["key"], value)
    await state.clear()
    await message.answer("✅ Saqlandi", reply_markup=menu())


# ---------- demo dars ----------
@router.callback_query(F.data == "cm:demo")
async def ask_demo(call: CallbackQuery, state: FSMContext):
    await state.set_state(Edit.demo)
    await show(call, "Demo darsni yuboring: video, fayl yoki havolali matn.\n"
                     "Yuborgan xabaringizni chatdan o'chirmang.", kb.ik(BACK))


@router.message(Edit.demo)
async def save_demo(message: Message, state: FSMContext):
    await db.set_setting("demo_chat", str(message.chat.id))
    await db.set_setting("demo_msg", str(message.message_id))
    await state.clear()
    await message.answer("✅ Demo dars saqlandi", reply_markup=menu())
