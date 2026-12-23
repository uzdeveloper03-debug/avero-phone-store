from datetime import date
from sqlalchemy import select

from .models import Profile, Message


VIRTUAL_PROFILES = [
    # 10 virtual women
    {"id": 1, "name": "Madina", "birth": date(2001, 4, 12), "gender": "female", "city": "Toshkent", "bio": "Qahvaxonalar, sayr va yangi joylarni kashf qilishni yoqtiraman. Samimiy suhbat tarafdoriman ☕", "interests": "sayohat,qahva,fotografiya,musiqa", "style": "warm", "photo": "https://randomuser.me/api/portraits/women/11.jpg"},
    {"id": 2, "name": "Sevara", "birth": date(1999, 8, 3), "gender": "female", "city": "Samarqand", "bio": "Kitob, tarixiy ko‘chalar va sokin kechalar. Hazilni ham tushunaman :)", "interests": "kitoblar,tarix,kinolar,tabiat", "style": "thoughtful", "photo": "https://randomuser.me/api/portraits/women/12.jpg"},
    {"id": 3, "name": "Malika", "birth": date(2002, 1, 25), "gender": "female", "city": "Buxoro", "bio": "Raqs, moda va mazali desertlar. Kayfiyatni ko‘taradigan insonlarni qadrlayman ✨", "interests": "raqs,moda,desertlar,do‘stlar", "style": "playful", "photo": "https://randomuser.me/api/portraits/women/13.jpg"},
    {"id": 4, "name": "Dilnoza", "birth": date(1998, 6, 18), "gender": "female", "city": "Farg‘ona", "bio": "Sport bilan shug‘ullanaman, tabiatda dam olishni yaxshi ko‘raman. Suhbat tabiiy bo‘lsa bas.", "interests": "fitness,tabiat,velosiped,musiqa", "style": "direct", "photo": "https://randomuser.me/api/portraits/women/14.jpg"},
    {"id": 5, "name": "Aziza", "birth": date(2000, 10, 7), "gender": "female", "city": "Andijon", "bio": "Quvnoqman, yangi retseptlar va kichik sayohatlarga qiziqaman 😊", "interests": "pazandachilik,sayohat,seriallar,do‘stlar", "style": "energetic", "photo": "https://randomuser.me/api/portraits/women/15.jpg"},
    {"id": 6, "name": "Kamila", "birth": date(2003, 3, 9), "gender": "female", "city": "Namangan", "bio": "Rasm chizish, dizayn va musiqa. Ba’zan biroz uyatchanman, lekin suhbatga ochiqman.", "interests": "dizayn,rasm,musiqa,kofe", "style": "shy", "photo": "https://randomuser.me/api/portraits/women/16.jpg"},
    {"id": 7, "name": "Nilufar", "birth": date(1997, 12, 2), "gender": "female", "city": "Qarshi", "bio": "Maqsadlarim ko‘p: ish, sayohat va o‘zim ustimda ishlash. Mazmunli suhbat yoqadi.", "interests": "biznes,rivojlanish,sayohat,kitob", "style": "thoughtful", "photo": "https://randomuser.me/api/portraits/women/17.jpg"},
    {"id": 8, "name": "Yasmina", "birth": date(2001, 7, 21), "gender": "female", "city": "Nukus", "bio": "Tabassum, dengiz manzaralari va yaxshi musiqa. Juda rasmiy suhbatlarni yoqtirmayman 😄", "interests": "musiqa,tabiat,foto,sayr", "style": "playful", "photo": "https://randomuser.me/api/portraits/women/18.jpg"},
    {"id": 9, "name": "Laylo", "birth": date(2000, 2, 14), "gender": "female", "city": "Urganch", "bio": "Kino, teatr va shirin suhbatlar. Odamning hazili va dunyoqarashi muhim.", "interests": "kino,teatr,kitoblar,qahva", "style": "witty", "photo": "https://randomuser.me/api/portraits/women/19.jpg"},
    {"id": 10, "name": "Sofia", "birth": date(1999, 5, 30), "gender": "female", "city": "Jizzax", "bio": "Ingliz tili, yugurish va yangi taassurotlar. Ochiq va hurmatli muloqotni qadrlayman.", "interests": "tillar,sport,sayohat,ta’lim", "style": "calm", "photo": "https://randomuser.me/api/portraits/women/20.jpg"},
    # 10 virtual men
    {"id": 11, "name": "Aziz", "birth": date(1998, 9, 16), "gender": "male", "city": "Toshkent", "bio": "Texnologiya, sport va yangi joylar. Hazil-mutoyiba bilan suhbatlashishni yoqtiraman.", "interests": "texnologiya,futbol,sayohat,kino", "style": "witty", "photo": "https://randomuser.me/api/portraits/men/11.jpg"},
    {"id": 12, "name": "Bekzod", "birth": date(2000, 11, 5), "gender": "male", "city": "Samarqand", "bio": "Musiqa tinglayman, mashina va tabiatga qiziqaman. Oddiylik tarafdoriman.", "interests": "mashinalar,musiqa,tabiat,sport", "style": "calm", "photo": "https://randomuser.me/api/portraits/men/12.jpg"},
    {"id": 13, "name": "Jasur", "birth": date(1997, 3, 27), "gender": "male", "city": "Buxoro", "bio": "Kitob va tarixni yaxshi ko‘raman. Suhbatda samimiylik men uchun birinchi o‘rinda.", "interests": "kitob,tarix,shaxmat,qahva", "style": "thoughtful", "photo": "https://randomuser.me/api/portraits/men/13.jpg"},
    {"id": 14, "name": "Sardor", "birth": date(2002, 6, 11), "gender": "male", "city": "Farg‘ona", "bio": "Faol hayot tarzi, futbol va do‘stlar bilan sayr. Kayfiyat doim yaxshi bo‘lsin 😎", "interests": "futbol,fitness,sayr,musiqa", "style": "energetic", "photo": "https://randomuser.me/api/portraits/men/14.jpg"},
    {"id": 15, "name": "Timur", "birth": date(1999, 1, 8), "gender": "male", "city": "Andijon", "bio": "Dizayn va biznesga qiziqaman. Yangi fikrlar va qiziqarli suhbatlarni yoqtiraman.", "interests": "biznes,dizayn,texnologiya,kitob", "style": "direct", "photo": "https://randomuser.me/api/portraits/men/15.jpg"},
    {"id": 16, "name": "Oybek", "birth": date(2001, 10, 19), "gender": "male", "city": "Namangan", "bio": "Hazilkashman, lekin kerak bo‘lsa jiddiy ham gaplashaman. Kinolar va sayohat yoqadi.", "interests": "komediya,kino,sayohat,futbol", "style": "playful", "photo": "https://randomuser.me/api/portraits/men/16.jpg"},
    {"id": 17, "name": "Diyor", "birth": date(2003, 4, 4), "gender": "male", "city": "Qarshi", "bio": "Talabaman, yangi narsalarni o‘rganaman. Qiziqishlarimiz o‘xshash bo‘lsa, zo‘r.", "interests": "ta’lim,IT,musiqa,kitob", "style": "shy", "photo": "https://randomuser.me/api/portraits/men/17.jpg"},
    {"id": 18, "name": "Rustam", "birth": date(1996, 7, 23), "gender": "male", "city": "Nukus", "bio": "Sport, baliq ovlash va tabiat qo‘ynida dam olish. Ochiq gaplashishni yaxshi ko‘raman.", "interests": "sport,tabiat,baliq ovlash,sayohat", "style": "warm", "photo": "https://randomuser.me/api/portraits/men/18.jpg"},
    {"id": 19, "name": "Amir", "birth": date(2000, 5, 13), "gender": "male", "city": "Urganch", "bio": "Fotografiya va musiqa. Shahar bo‘ylab yangi joylarni topish — sevimli mashg‘ulotim.", "interests": "fotografiya,musiqa,kofe,sayr", "style": "curious", "photo": "https://randomuser.me/api/portraits/men/19.jpg"},
    {"id": 20, "name": "Murod", "birth": date(1998, 12, 29), "gender": "male", "city": "Termiz", "bio": "Ish, sport va oila bilan vaqt. Hurmat va samimiyatni qadrlayman.", "interests": "sport,biznes,kitoblar,osh", "style": "direct", "photo": "https://randomuser.me/api/portraits/men/20.jpg"},
]


def seed_virtual_profiles(db):
    for item in VIRTUAL_PROFILES:
        telegram_id = -980000000 - item["id"]
        profile = db.scalar(select(Profile).where(Profile.telegram_id == telegram_id))
        if profile:
            continue
        db.add(Profile(
            telegram_id=telegram_id,
            name=item["name"],
            birth_date=item["birth"],
            gender=item["gender"],
            looking_for="male" if item["gender"] == "female" else "female",
            city=item["city"],
            bio=item["bio"],
            interests=item["interests"],
            photos="",
            active=True,
            is_virtual=True,
            persona_style=item["style"],
            virtual_photo_url=item["photo"],
        ))
    db.commit()


def virtual_reply(profile, message, language, turn):
    ru = language == "ru"
    style = profile.persona_style or "warm"
    msg = (message or "").lower()
    if any(x in msg for x in ("привет", "здравств", "салам", "ассалом", "salom", "hello")):
        pool = (["Привет 🙂 Рада знакомству! Как проходит твой день?", "Привет! 😊 Чем обычно любишь заниматься после работы или учёбы?"] if ru else ["Salom 🙂 Tanishganimdan xursandman! Kuningiz qanday o‘tyapti?", "Salom! 😊 Ish yoki o‘qishdan keyin nimalar bilan shug‘ullanishni yoqtirasiz?"])
    elif any(x in msg for x in ("как дела", "что делаешь", "qandays", "nima qilyapsan")):
        pool = (["Всё хорошо, спасибо 🙂 А у тебя как?", "Спокойный день, немного отдыхаю. А ты чем занят?"] if ru else ["Yaxshi, rahmat 🙂 O‘zingiz-chi?", "Bugun sokin kun, biroz dam olyapman. Siz nima bilan bandsiz?"])
    elif any(x in msg for x in ("откуда", "какой город", "qayerdansan", "qaysi shahar")):
        pool = ([f"Я из {profile.city} 🙂 А ты откуда?" ] if ru else [f"Men {profile.city} shahridanman 🙂 Siz qayerdansiz?"])
    else:
        pools = {
            "warm": (["Звучит интересно 🙂 Расскажешь чуть подробнее?", "Мне нравится такой подход. А что тебе ещё интересно?"], ["Qiziqarli ekan 🙂 Biroz batafsilroq aytib berasizmi?", "Bu fikr menga yoqdi. Yana nimalarga qiziqasiz?"]),
            "playful": (["Ха, неплохо 😄 А чем ещё удивишь?", "Уже интереснее 😉 И какой у тебя план на вечер?"], ["Ha, yomon emas 😄 Yana qanday qiziq gaplaringiz bor?", "Qiziq bo‘lyapti 😉 Kechqurunga rejangiz qanday?"]),
            "thoughtful": (["Интересная мысль. А почему ты так считаешь?", "Люблю разговоры со смыслом. Что для тебя сейчас важно?"], ["Qiziqarli fikr. Nega shunday deb o‘ylaysiz?", "Mazmunli suhbatlarni yoqtiraman. Hozir siz uchun nima muhim?"]),
            "direct": (["Понял 🙂 А что ты обычно ценишь в общении?", "Давай без сложностей: расскажи, чем увлекаешься."], ["Tushunarli 🙂 Muloqotda nimani qadrlaysiz?", "Keling, oddiy gaplashamiz: nimalarga qiziqasiz?"]),
            "energetic": (["О, класс! 🔥 Что ещё любишь делать в свободное время?", "Звучит круто 😄 Есть любимое место в твоём городе?"], ["Zo‘r! 🔥 Bo‘sh vaqtingizda yana nimalar qilasiz?", "Ajoyib 😄 Shaharingizda sevimli joyingiz bormi?"]),
            "shy": (["Здорово 🙂 Я не всегда сразу нахожу слова, но мне интересно.", "Хорошо звучит 😊 А как обычно проводишь выходные?"], ["Yaxshi 🙂 Ba’zan darrov gap topolmayman, lekin suhbat qiziq.", "Yaxshi ekan 😊 Dam olish kunlarini odatda qanday o‘tkazasiz?"]),
            "witty": (["Хороший заход 😄 Теперь твоя очередь задать интересный вопрос.", "Кажется, скучно не будет 😉 Что тебя может рассмешить?"], ["Yaxshi boshladingiz 😄 Endi sizdan qiziqarli savol kutaman.", "Zerikmaydiganga o‘xshaydi 😉 Sizni nima kuldiradi?"]),
            "curious": (["А вот это любопытно! Как ты к этому пришёл?", "Хочу узнать тебя получше 🙂 Что тебя вдохновляет?"], ["Bu juda qiziq! Bunga qanday qiziqib qoldingiz?", "Sizni yaxshiroq bilmoqchiman 🙂 Sizga nima ilhom beradi?"]),
            "calm": (["Понимаю. Мне нравится спокойное общение без спешки.", "Да, согласна 🙂 А что помогает тебе расслабиться?"], ["Tushundim. Shoshilmasdan, sokin suhbat yoqadi.", "Ha, qo‘shilaman 🙂 Sizga nima dam olishga yordam beradi?"]),
        }
        ru_pool, uz_pool = pools.get(style, pools["warm"])
        pool = ru_pool if ru else uz_pool
    return pool[turn % len(pool)]
