"""Google Sheets va Excel. Sheets sozlanmagan bo'lsa, jimgina o'tkazib yuboriladi."""
import asyncio
import io
import logging

from openpyxl import Workbook
from openpyxl.styles import Font

from .config import config
from .texts import STATUSES

log = logging.getLogger(__name__)
_lock = asyncio.Lock()
_tasks: set[asyncio.Task] = set()

HEADER = ["№", "Sana", "Ism-familiya", "Telefon", "Username", "Turi",
          "Kurs", "Vaqt", "Holat", "Menejer", "Yangilangan"]
SLOT_NAMES = {"morning": "Ertalab", "day": "Tushdan keyin",
              "evening": "Kechki", "online": "Onlayn"}


def row_of(lead) -> list:
    return [
        lead["id"], lead["created_at"], lead["name"], lead["phone"],
        f"@{lead['username']}" if lead["username"] else "",
        "Ochiq dars" if lead["kind"] == "trial" else "Kurs",
        lead["course_title"] or "", SLOT_NAMES.get(lead["time_slot"], ""),
        STATUSES[lead["status"]], lead["manager"] or "", lead["updated_at"],
    ]


def enabled() -> bool:
    return bool(config.sheet_id) and config.credentials_file.exists()


def _worksheet():
    import gspread
    client = gspread.service_account(filename=str(config.credentials_file))
    sheet = client.open_by_key(config.sheet_id).sheet1
    if not sheet.row_values(1):
        sheet.append_row(HEADER)
    return sheet


def _upsert(row: list) -> None:
    sheet = _worksheet()
    ids = sheet.col_values(1)
    key = str(row[0])
    # RAW: foydalanuvchi yozgan "=..." formula sifatida bajarilmaydi
    if key in ids:
        sheet.update([row], f"A{ids.index(key) + 1}", value_input_option="RAW")
    else:
        sheet.append_row(row, value_input_option="RAW")


def _rewrite(rows: list[list]) -> None:
    sheet = _worksheet()
    sheet.clear()
    sheet.update([HEADER, *rows], "A1", value_input_option="RAW")


async def _guarded(func, *args) -> bool:
    async with _lock:
        try:
            await asyncio.to_thread(func, *args)
            return True
        except Exception:  # tarmoq/ruxsat xatosi botni to'xtatmasin
            log.exception("Google Sheets xatosi")
            return False


def push(lead) -> None:
    """Fonda yozadi, foydalanuvchi kutib qolmaydi."""
    if not enabled():
        return
    task = asyncio.create_task(_guarded(_upsert, row_of(lead)))
    _tasks.add(task)
    task.add_done_callback(_tasks.discard)


async def sync_all(leads) -> bool:
    return await _guarded(_rewrite, [row_of(x) for x in reversed(leads)])


def excel(leads) -> bytes:
    book = Workbook()
    sheet = book.active
    sheet.title = "Arizalar"
    sheet.append(HEADER)
    for lead in reversed(leads):
        sheet.append(row_of(lead))
        for cell in sheet[sheet.max_row]:
            if isinstance(cell.value, str):
                cell.data_type = "s"  # formula in'ektsiyasidan himoya
    for cell in sheet[1]:
        cell.font = Font(bold=True)
    for letter, width in zip("ABCDEFGHIJK", (6, 18, 28, 18, 18, 12, 24, 16, 18, 20, 18)):
        sheet.column_dimensions[letter].width = width
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    buffer = io.BytesIO()
    book.save(buffer)
    return buffer.getvalue()
