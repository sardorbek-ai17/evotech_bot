"""Tugmalar."""
from aiogram.types import (InlineKeyboardButton, InlineKeyboardMarkup,
                           KeyboardButton, ReplyKeyboardMarkup)

from .texts import SLOTS, STATUSES, t


def ik(*rows) -> InlineKeyboardMarkup:
    """ik([("Matn", "callback"), ("Sayt", "https://...")], ...)"""
    keyboard = []
    for row in rows:
        buttons = []
        for text, data in row:
            if data.startswith(("http://", "https://")):
                buttons.append(InlineKeyboardButton(text=text, url=data))
            else:
                buttons.append(InlineKeyboardButton(text=text, callback_data=data))
        keyboard.append(buttons)
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def languages() -> InlineKeyboardMarkup:
    return ik([("🇺🇿 O'zbekcha", "lang:uz"), ("🇷🇺 Русский", "lang:ru")])


def main_menu(lang: str) -> InlineKeyboardMarkup:
    b = lambda key, data: (t(lang, key), data)
    return ik(
        [b("b_courses", "courses"), b("b_trial", "trial")],
        [b("b_register", "apply:0")],
        [b("b_prices", "page:prices"), b("b_portfolio", "page:portfolio")],
        [b("b_faq", "faq"), b("b_operator", "operator")],
        [b("b_contacts", "page:contacts"), b("b_lang", "lang")],
    )


def home(lang: str) -> InlineKeyboardMarkup:
    return ik([(t(lang, "b_home"), "home")])


def cancel(lang: str) -> InlineKeyboardMarkup:
    return ik([(t(lang, "b_cancel"), "home")])


def phone(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t(lang, "b_contact"), request_contact=True)],
                  [KeyboardButton(text=t(lang, "b_cancel"))]],
        resize_keyboard=True, one_time_keyboard=True)


def time_slots(lang: str) -> InlineKeyboardMarkup:
    rows = [[(t(lang, f"t_{slot}"), f"slot:{slot}")] for slot in SLOTS]
    return ik(*rows, [(t(lang, "b_cancel"), "home")])


def lead_status(lead_id: int) -> InlineKeyboardMarkup:
    return ik(
        [(STATUSES["contacted"], f"st:{lead_id}:contacted"),
         (STATUSES["paid"], f"st:{lead_id}:paid")],
        [(STATUSES["canceled"], f"st:{lead_id}:canceled")],
    )
