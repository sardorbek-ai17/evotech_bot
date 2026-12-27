"""Ariza kartochkasi va menejerlar guruhiga yuborish."""
import logging

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError

from . import keyboards as kb
from . import sheets
from .config import config
from .texts import STATUSES
from .utils import esc

log = logging.getLogger(__name__)


def card(lead) -> str:
    lines = [
        f"<b>Ariza №{lead['id']}</b> — {STATUSES[lead['status']]}",
        "",
        f"👤 {esc(lead['name'])}",
        f"📞 {esc(lead['phone'])}",
        f"✈️ {'@' + esc(lead['username']) if lead['username'] else '—'} "
        f"(<a href='tg://user?id={lead['user_id']}'>profil</a>)",
    ]
    if lead["kind"] == "trial":
        lines.append("🎁 Bepul ochiq darsga yozildi")
    else:
        lines.append(f"📚 {esc(lead['course_title'])}")
        lines.append(f"🕒 {sheets.SLOT_NAMES.get(lead['time_slot'], '—')}")
    lines.append(f"🗓 {lead['created_at']}")
    if lead["manager"]:
        lines.append(f"✍️ {esc(lead['manager'])}, {lead['updated_at']}")
    return "\n".join(lines)


async def publish(bot: Bot, lead) -> None:
    """Yangi arizani guruhga va Sheets'ga yuboradi."""
    sheets.push(lead)
    targets = [config.manager_group_id] if config.manager_group_id else list(config.admin_ids)
    for chat_id in targets:
        try:
            await bot.send_message(chat_id, card(lead), reply_markup=kb.lead_status(lead["id"]))
        except TelegramAPIError as error:
            log.error("Ariza №%s %s ga yuborilmadi: %s", lead["id"], chat_id, error)
