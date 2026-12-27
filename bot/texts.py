"""Interfeys matnlari (o'zbekcha va ruscha)."""

T = {
    "uz": {
        "menu": "Kerakli bo'limni tanlang 👇",
        "b_courses": "📚 Kurslar", "b_trial": "🎁 Bepul dars / Sinov",
        "b_register": "📝 Ro'yxatdan o'tish", "b_prices": "💰 Narxlar va chegirmalar",
        "b_faq": "❓ Savol-javob", "b_operator": "👨‍💼 Operator",
        "b_portfolio": "🏆 Natijalar", "b_contacts": "📍 Manzil va aloqa",
        "b_lang": "🌐 Til / Язык", "b_back": "⬅️ Orqaga", "b_home": "🏠 Bosh sahifa",
        "b_cancel": "✖️ Bekor qilish", "b_contact": "📱 Raqamni yuborish",
        "b_apply": "📝 Ro'yxatdan o'tish", "b_syllabus": "📄 Dastur (syllabus)",
        "b_open_lesson": "📅 Ochiq darsga yozilish", "b_demo": "▶️ Demo dars",
        "b_quiz": "🧭 Kasb tanlash testi", "b_write": "✍️ Savol yozish",
        "b_chat": "💬 Operator chati", "b_sub": "📢 Kanalga o'tish",
        "b_check": "✅ Obuna bo'ldim",
        "courses": "📚 <b>Kurslarimiz</b>\nBatafsil ko'rish uchun tanlang:",
        "no_courses": "Hozircha kurslar qo'shilmagan.",
        "card": "📘 <b>{title}</b>\n\n{desc}\n\n⏳ <b>Davomiyligi:</b> {duration}\n"
                "🗓 <b>Darslar:</b> {lessons}\n👤 <b>Kimlar uchun:</b> {audience}\n"
                "🧩 <b>Kerakli bilim:</b> {prereq}",
        "no_syllabus": "Dastur hali yuklanmagan. Ro'yxatdan o'ting, menejer yuboradi.",
        "not_found": "Ma'lumot topilmadi.",
        "ask_name": "✍️ Ism va familiyangizni yozing:",
        "bad_name": "Iltimos, ism-familiyani matn ko'rinishida yozing (3–60 belgi).",
        "ask_phone": "📱 Pastdagi tugma orqali raqamingizni yuboring "
                     "(yoki +998901234567 ko'rinishida yozing):",
        "bad_phone": "Raqam noto'g'ri. Tugmani bosing yoki +998901234567 ko'rinishida yozing.",
        "foreign_contact": "Iltimos, o'zingizning raqamingizni yuboring.",
        "ask_course": "📚 Qaysi kursga yozilmoqchisiz?",
        "ask_time": "🕒 Sizga qulay vaqt:",
        "t_morning": "🌅 Ertalab", "t_day": "☀️ Tushdan keyin",
        "t_evening": "🌙 Kechki", "t_online": "💻 Onlayn",
        "done": "✅ Arizangiz qabul qilindi (№{id}). Menejerimiz tez orada bog'lanadi.",
        "duplicate": "Sizning bunday arizangiz bor. Menejerimiz tez orada bog'lanadi.",
        "cancelled": "Bekor qilindi.", "phone_ok": "✅ Qabul qilindi.",
        "trial_menu": "Quyidagilardan birini tanlang 👇",
        "no_demo": "Demo dars tez orada qo'shiladi.",
        "quiz_result": "🎯 Sizga mos yo'nalish: <b>{title}</b>",
        "quiz_none": "Sizga mos kursni tanlashda operatorimiz yordam beradi.",
        "faq": "❓ <b>Ko'p beriladigan savollar</b>",
        "operator": "👨‍💼 Savolingizni shu yerda yozib qoldiring yoki operator chatiga o'ting.",
        "ask_question": "✍️ Savolingizni bitta xabarda yozing:",
        "question_sent": "✅ Savolingiz yuborildi. Javob shu botga keladi.",
        "question_failed": "Hozir yuborib bo'lmadi. Birozdan so'ng urinib ko'ring.",
        "reply_from": "👨‍💼 <b>Operator javobi:</b>",
        "need_sub": "Materialni olish uchun avval kanalimizga obuna bo'ling.",
        "not_sub": "Siz hali obuna bo'lmagansiz.",
        "sub_ok": "Rahmat! Endi materialni olishingiz mumkin, tugmani qayta bosing.",
        "fallback": "Menyudan foydalaning 👇",
    },
    "ru": {
        "menu": "Выберите нужный раздел 👇",
        "b_courses": "📚 Курсы", "b_trial": "🎁 Бесплатный урок / Тест",
        "b_register": "📝 Записаться", "b_prices": "💰 Цены и скидки",
        "b_faq": "❓ Вопросы и ответы", "b_operator": "👨‍💼 Оператор",
        "b_portfolio": "🏆 Результаты", "b_contacts": "📍 Адрес и контакты",
        "b_lang": "🌐 Til / Язык", "b_back": "⬅️ Назад", "b_home": "🏠 Главная",
        "b_cancel": "✖️ Отмена", "b_contact": "📱 Отправить номер",
        "b_apply": "📝 Записаться", "b_syllabus": "📄 Программа курса",
        "b_open_lesson": "📅 Записаться на открытый урок", "b_demo": "▶️ Демо-урок",
        "b_quiz": "🧭 Тест по выбору профессии", "b_write": "✍️ Задать вопрос",
        "b_chat": "💬 Чат с оператором", "b_sub": "📢 Перейти в канал",
        "b_check": "✅ Я подписался",
        "courses": "📚 <b>Наши курсы</b>\nВыберите, чтобы узнать подробнее:",
        "no_courses": "Курсы пока не добавлены.",
        "card": "📘 <b>{title}</b>\n\n{desc}\n\n⏳ <b>Длительность:</b> {duration}\n"
                "🗓 <b>Уроки:</b> {lessons}\n👤 <b>Для кого:</b> {audience}\n"
                "🧩 <b>Требования:</b> {prereq}",
        "no_syllabus": "Программа ещё не загружена. Запишитесь, менеджер её пришлёт.",
        "not_found": "Информация не найдена.",
        "ask_name": "✍️ Напишите ваши имя и фамилию:",
        "bad_name": "Напишите имя и фамилию текстом (3–60 символов).",
        "ask_phone": "📱 Отправьте номер кнопкой ниже (или напишите в формате +998901234567):",
        "bad_phone": "Неверный номер. Нажмите кнопку или напишите +998901234567.",
        "foreign_contact": "Пожалуйста, отправьте свой номер.",
        "ask_course": "📚 На какой курс хотите записаться?",
        "ask_time": "🕒 Удобное время:",
        "t_morning": "🌅 Утро", "t_day": "☀️ После обеда",
        "t_evening": "🌙 Вечер", "t_online": "💻 Онлайн",
        "done": "✅ Заявка принята (№{id}). Менеджер скоро свяжется с вами.",
        "duplicate": "У вас уже есть такая заявка. Менеджер скоро свяжется.",
        "cancelled": "Отменено.", "phone_ok": "✅ Принято.",
        "trial_menu": "Выберите вариант 👇",
        "no_demo": "Демо-урок скоро появится.",
        "quiz_result": "🎯 Вам подходит направление: <b>{title}</b>",
        "quiz_none": "Оператор поможет подобрать подходящий курс.",
        "faq": "❓ <b>Частые вопросы</b>",
        "operator": "👨‍💼 Оставьте вопрос здесь или перейдите в чат оператора.",
        "ask_question": "✍️ Напишите вопрос одним сообщением:",
        "question_sent": "✅ Вопрос отправлен. Ответ придёт в этот бот.",
        "question_failed": "Сейчас отправить не удалось. Попробуйте позже.",
        "reply_from": "👨‍💼 <b>Ответ оператора:</b>",
        "need_sub": "Чтобы получить материал, подпишитесь на наш канал.",
        "not_sub": "Вы ещё не подписались.",
        "sub_ok": "Спасибо! Теперь нажмите кнопку материала ещё раз.",
        "fallback": "Воспользуйтесь меню 👇",
    },
}

# Kasb tanlash testi: har javob bitta yo'nalishga ball qo'shadi
QUIZ = [
    {"uz": "Sizga nima ko'proq yoqadi?", "ru": "Что вам нравится больше?", "a": [
        ("backend", "Mantiqiy masalalar", "Логические задачи"),
        ("frontend", "Ko'rinadigan narsa yasash", "Делать то, что видно"),
        ("design", "Rasm va ranglar", "Рисунок и цвет")]},
    {"uz": "Qaysi natija sizni quvontiradi?", "ru": "Какой результат вас радует?", "a": [
        ("design", "Chiroyli logotip", "Красивый логотип"),
        ("backend", "Ishlayotgan bot yoki tizim", "Работающий бот или система"),
        ("frontend", "Zamonaviy sayt", "Современный сайт")]},
    {"uz": "Bo'sh vaqtda nima qilasiz?", "ru": "Чем занимаетесь в свободное время?", "a": [
        ("frontend", "Saytlarni kuzataman", "Изучаю сайты"),
        ("design", "Foto/video tahrirlayman", "Редактирую фото/видео"),
        ("backend", "Boshqotirma yechaman", "Решаю головоломки")]},
    {"uz": "Kuchli tomoningiz?", "ru": "Ваша сильная сторона?", "a": [
        ("backend", "Sabr va tahlil", "Терпение и анализ"),
        ("design", "Ijodkorlik", "Креативность"),
        ("frontend", "Ikkalasining uyg'unligi", "Сочетание того и другого")]},
]

STATUSES = {
    "new": "🆕 Yangi",
    "contacted": "📞 Bog'lanildi",
    "paid": "💰 To'lov qildi",
    "canceled": "❌ Bekor qilindi",
}

SLOTS = ("morning", "day", "evening", "online")


def t(lang: str, key: str) -> str:
    return T.get(lang, T["uz"])[key]
