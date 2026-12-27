"""/admin: statistika, arizalar, broadcast, majburiy obuna, eksport."""
import asyncio
import logging

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError, TelegramForbiddenError, TelegramRetryAfter
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, CallbackQuery, Message

from .. import keyboards as kb
from .. import leads, sheets
from ..config import config
from ..db import db
from ..texts import STATUSES
from ..utils import esc, show

log = logging.getLogger(__name__)
router = Router(name="admin")
router.message.filter(F.chat.type == "private", F.from_user.id.in_(config.admin_ids))
router.callback_query.filter(F.from_user.id.in_(config.admin_ids))

PAGE = 8
BACK = [("⬅️ Admin menyu", "adm:home")]
_tasks: set[asyncio.Task] = set()


class Broadcast(StatesGroup):
    message = State()
    confirm = State()


class Channel(StatesGroup):
    wait = State()


def menu():
    return kb.ik(
        [("📊 Statistika", "adm:stats"), ("📋 Arizalar", "adm:leads")],
        [("📢 Broadcast", "adm:bc"), ("🔒 Majburiy obuna", "adm:sub")],
        [("📚 Kurslar", "cm:courses"), ("❓ FAQ", "cm:faq")],
        [("📝 Sahifa matnlari", "cm:pages"), ("▶️ Demo dars", "cm:demo")],
        [("📥 Excel", "adm:excel")],
    )


TITLE = "⚙️ <b>Evo Tech Academy — Admin panel</b>\nBo'limni tanlang:"


@router.message(Command("admin"))
async def admin(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(TITLE, reply_markup=menu())


@router.callback_query(F.data == "adm:home")
async def admin_home(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await show(call, TITLE, menu())


# ---------- statistika ----------
@router.callback_query(F.data == "adm:stats")
async def stats(call: CallbackQuery):
    s = await db.stats()
    by_status = {r["status"]: r["n"] for r in s["by_status"]}
    top = "\n".join(f"{i}. {esc(r['course_title'])} — <b>{r['n']}</b>"
                    for i, r in enumerate(s["by_course"], 1)) or "Hali ariza yo'q"
    statuses = "\n".join(f"{name}: <b>{by_status.get(k, 0)}</b>" for k, name in STATUSES.items())
    await show(call, (
        f"📊 <b>Statistika</b>\n\n👥 Foydalanuvchilar: <b>{s['users']}</b> "
        f"(bloklagan: {s['blocked']})\n📝 Jami arizalar: <b>{s['leads']}</b>\n"
        f"📅 Oxirgi 7 kun: <b>{s['week']}</b>\n🎁 Ochiq darsga: <b>{s['trial']}</b>\n\n"
        f"{statuses}\n\n🔥 <b>Kurslar bo'yicha:</b>\n{top}"), kb.ik(BACK))


# ---------- arizalar ----------
@router.callback_query(F.data == "adm:leads")
async def lead_filters(call: CallbackQuery):
    rows = [[(name, f"adm:list:{key}:0")] for key, name in STATUSES.items()]
    await show(call, "📋 Qaysi arizalar?", kb.ik(*rows, [("Hammasi", "adm:list:all:0")], BACK))


@router.callback_query(F.data.startswith("adm:list:"))
async def lead_list(call: CallbackQuery):
    _, _, status, offset = call.data.split(":")
    offset = int(offset)
    items = await db.leads(None if status == "all" else status, PAGE + 1, offset)
    rows = [[(f"№{x['id']} · {x['name'][:25]} · {STATUSES[x['status']]}", f"adm:lead:{x['id']}")]
            for x in items[:PAGE]]
    nav = []
    if offset:
        nav.append(("◀️", f"adm:list:{status}:{max(offset - PAGE, 0)}"))
    if len(items) > PAGE:
        nav.append(("▶️", f"adm:list:{status}:{offset + PAGE}"))
    if nav:
        rows.append(nav)
    text = "📋 Arizani tanlang:" if items else "Arizalar yo'q."
    await show(call, text, kb.ik(*rows, [("⬅️ Orqaga", "adm:leads")]))


@router.callback_query(F.data.startswith("adm:lead:"))
async def lead_card(call: CallbackQuery):
    lead = await db.lead(int(call.data.split(":")[2]))
    if not lead:
        await call.answer("Topilmadi")
        return
    await call.message.answer(leads.card(lead), reply_markup=kb.lead_status(lead["id"]))
    await call.answer()


# ---------- eksport ----------
@router.callback_query(F.data == "adm:excel")
async def export(call: CallbackQuery):
    await call.answer("Tayyorlanmoqda…")
    data = sheets.excel(await db.leads())
    await call.message.answer_document(BufferedInputFile(data, "arizalar.xlsx"))


@router.callback_query(F.data == "adm:sync")
async def sync(call: CallbackQuery):
    if not sheets.enabled():
        await call.answer("Google Sheets sozlanmagan (README ga qarang)", show_alert=True)
        return
    await call.answer("Sinxronlanmoqda…")
    ok = await sheets.sync_all(await db.leads())
    await call.message.answer("✅ Jadval yangilandi" if ok else "❌ Xato. Terminaldagi logni ko'ring")


# ---------- broadcast ----------
@router.callback_query(F.data == "adm:bc")
async def bc_audience(call: CallbackQuery, state: FSMContext):
    await state.clear()
    rows = [[(f"📚 {c['title_uz']}", f"adm:bc:{c['id']}")] for c in await db.courses(False)]
    await show(call, "📢 Kimlarga yuboramiz?", kb.ik([("👥 Hammaga", "adm:bc:0")], *rows, BACK))


@router.callback_query(F.data.startswith("adm:bc:"))
async def bc_ask(call: CallbackQuery, state: FSMContext):
    course_id = int(call.data.split(":")[2]) or None
    count = len(await db.audience(course_id))
    if not count:
        await call.answer("Bu guruhda foydalanuvchi yo'q", show_alert=True)
        return
    await state.set_state(Broadcast.message)
    await state.update_data(course_id=course_id)
    await show(call, f"Qabul qiluvchilar: <b>{count}</b>\n"
                     "Xabarni yuboring (matn, rasm yoki video):", kb.ik(BACK))


@router.message(Broadcast.message)
async def bc_preview(message: Message, state: FSMContext):
    if message.media_group_id:
        await message.answer("Albom qo'llab-quvvatlanmaydi. Bitta xabar yuboring.")
        return
    await state.update_data(msg_id=message.message_id)
    await state.set_state(Broadcast.confirm)
    await message.copy_to(message.chat.id)
    await message.answer("Yuqoridagi xabar yuborilsinmi?",
                         reply_markup=kb.ik([("✅ Yuborish", "adm:send")], BACK))


@router.callback_query(Broadcast.confirm, F.data == "adm:send")
async def bc_send(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await state.clear()
    users = await db.audience(data["course_id"])
    await show(call, f"⏳ {len(users)} kishiga yuborilmoqda…", kb.ik(BACK))
    task = asyncio.create_task(
        deliver(call.bot, users, call.message.chat.id, data["msg_id"]))
    _tasks.add(task)
    task.add_done_callback(_tasks.discard)


async def deliver(bot: Bot, users: list[int], from_chat: int, msg_id: int) -> None:
    sent = failed = 0
    for user_id in users:
        for _ in range(3):
            try:
                await bot.copy_message(user_id, from_chat, msg_id)
                sent += 1
                break
            except TelegramRetryAfter as error:
                await asyncio.sleep(error.retry_after)
            except TelegramForbiddenError:
                await db.set_blocked(user_id)
                failed += 1
                break
            except TelegramAPIError as error:
                log.warning("Broadcast %s: %s", user_id, error)
                failed += 1
                break
        else:
            failed += 1
        await asyncio.sleep(0.05)  # Telegram limiti
    await bot.send_message(from_chat, f"📢 Tugadi.\n✅ Yetib bordi: {sent}\n❌ Bormadi: {failed}")


# ---------- majburiy obuna ----------
async def sub_screen(call: CallbackQuery):
    on = await db.get_setting("sub_on") == "1"
    title = await db.get_setting("channel_title")
    text = (f"🔒 <b>Majburiy obuna</b>\n\nKanal: {esc(title) if title else 'ulanmagan'}\n"
            f"Holat: {'✅ yoqilgan' if on else '⛔️ o‘chirilgan'}\n\n"
            "Syllabus va demo dars uchun amal qiladi.")
    rows = [[("🔗 Kanalni ulash", "adm:sub:set")]]
    if title:
        rows.append([("⛔️ O'chirish" if on else "✅ Yoqish", "adm:sub:toggle")])
    await show(call, text, kb.ik(*rows, BACK))


@router.callback_query(F.data == "adm:sub")
async def sub_open(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await sub_screen(call)


@router.callback_query(F.data == "adm:sub:toggle")
async def sub_toggle(call: CallbackQuery):
    on = await db.get_setting("sub_on") == "1"
    await db.set_setting("sub_on", "0" if on else "1")
    await sub_screen(call)


@router.callback_query(F.data == "adm:sub:set")
async def sub_set(call: CallbackQuery, state: FSMContext):
    await state.set_state(Channel.wait)
    await show(call, "Botni kanalga <b>admin</b> qiling, so'ng kanal @username ini yuboring "
                     "(yopiq kanal bo'lsa — kanaldan bitta postni forward qiling).", kb.ik(BACK))


@router.message(Channel.wait)
async def sub_save(message: Message, state: FSMContext):
    origin = getattr(message.forward_origin, "chat", None)
    target = origin.id if origin else (message.text or "").strip()
    try:
        chat = await message.bot.get_chat(target)
        me = await message.bot.get_chat_member(chat.id, message.bot.id)
        if chat.type != "channel" or me.status != "administrator":
            raise ValueError
        link = f"https://t.me/{chat.username}" if chat.username else chat.invite_link
        if not link:
            link = await message.bot.export_chat_invite_link(chat.id)
    except (TelegramAPIError, ValueError):
        await message.answer("❌ Kanal topilmadi yoki bot unda admin emas. Qayta yuboring.",
                             reply_markup=kb.ik(BACK))
        return
    for key, value in (("channel_id", str(chat.id)), ("channel_link", link),
                       ("channel_title", chat.title), ("sub_on", "1")):
        await db.set_setting(key, value)
    await state.clear()
    await message.answer(f"✅ Ulandi: {esc(chat.title)}", reply_markup=menu())
