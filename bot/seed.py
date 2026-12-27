"""Boshlang'ich NAMUNA ma'lumotlar. Ishga tushgach /admin orqali o'zgartiring."""


def _course(track, uz, ru):
    keys = ("title", "desc", "duration", "lessons", "audience", "prereq")
    data = {"track": track}
    data.update({f"{k}_uz": v for k, v in zip(keys, uz)})
    data.update({f"{k}_ru": v for k, v in zip(keys, ru)})
    return data


COURSES = [
    _course("backend",
            ("Python Backend", "Python, ma'lumotlar bazasi, API va Telegram botlar.",
             "6 oy", "Haftasiga 3 ta dars", "Boshlang'ich", "Kompyuterdan foydalana olish"),
            ("Python Backend", "Python, базы данных, API и Telegram-боты.",
             "6 месяцев", "3 урока в неделю", "Начинающие", "Уверенное владение компьютером")),
    _course("frontend",
            ("Frontend", "HTML, CSS, JavaScript va React.",
             "6 oy", "Haftasiga 3 ta dars", "Boshlang'ich", "Kompyuterdan foydalana olish"),
            ("Frontend", "HTML, CSS, JavaScript и React.",
             "6 месяцев", "3 урока в неделю", "Начинающие", "Уверенное владение компьютером")),
    _course("design",
            ("Grafik dizayn", "Figma, Photoshop va brending asoslari.",
             "3 oy", "Haftasiga 3 ta dars", "Boshlang'ich", "Talab qilinmaydi"),
            ("Графический дизайн", "Figma, Photoshop и основы брендинга.",
             "3 месяца", "3 урока в неделю", "Начинающие", "Не требуются")),
]

FAQ = [
    ("Darslar onlaynmi yoki oflaynmi?", "[Javobni admin panelda yozing]",
     "Занятия онлайн или офлайн?", "[Заполните ответ в админ-панели]"),
    ("Kompyuter kerakmi?", "[Javobni admin panelda yozing]",
     "Нужен ли компьютер?", "[Заполните ответ в админ-панели]"),
]

PAGES = {
    "about_uz": "🎓 <b>Evo Tech Academy</b>\n\nIT va dizayn yo'nalishlarida o'qitamiz.\n"
                "📍 Format va manzil: [to'ldiring]",
    "about_ru": "🎓 <b>Evo Tech Academy</b>\n\nОбучаем IT и дизайну.\n"
                "📍 Формат и адрес: [заполните]",
    "prices_uz": "💰 <b>Narxlar va chegirmalar</b>\n\n• Kurs narxlari: [to'ldiring]\n"
                 "• Bir martalik to'lov: [to'ldiring]\n• Bo'lib to'lash: [to'ldiring]\n"
                 "• Aksiya / grant: [to'ldiring]",
    "prices_ru": "💰 <b>Цены и скидки</b>\n\n• Стоимость курсов: [заполните]\n"
                 "• Оплата сразу: [заполните]\n• Рассрочка: [заполните]\n"
                 "• Акции / гранты: [заполните]",
    "portfolio_uz": "🏆 <b>Bitiruvchilar natijalari</b>\n\n[Ishlar va video-sharhlar havolasi]",
    "portfolio_ru": "🏆 <b>Результаты выпускников</b>\n\n[Ссылки на работы и видеоотзывы]",
    "contacts_uz": "📍 <b>Manzil va aloqa</b>\n\nXarita: [havola]\nIsh vaqti: [to'ldiring]\n"
                   "Telefon: [to'ldiring]\nTelegram / Instagram / YouTube: [havolalar]",
    "contacts_ru": "📍 <b>Адрес и контакты</b>\n\nКарта: [ссылка]\nЧасы работы: [заполните]\n"
                   "Телефон: [заполните]\nTelegram / Instagram / YouTube: [ссылки]",
    "trial_uz": "🎁 <b>Bepul ochiq dars</b>\n\nSana: [to'ldiring]\nMavzu: [to'ldiring]",
    "trial_ru": "🎁 <b>Бесплатный открытый урок</b>\n\nДата: [заполните]\nТема: [заполните]",
}
