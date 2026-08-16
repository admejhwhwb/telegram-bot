import os
import time
import sqlite3
import random
from collections import defaultdict

import httpx
from dotenv import load_dotenv

from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN تنظیم نشده")

if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY تنظیم نشده")

DB_NAME = "bot.db"

memory = defaultdict(list)
modes = defaultdict(lambda: "pink")
friend_mode = defaultdict(bool)


def init_db():
    con = sqlite3.connect(DB_NAME)

    con.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            first_name TEXT,
            username TEXT,
            created_at INTEGER
        )
    """)

    con.commit()
    con.close()


def register_user(user):
    con = sqlite3.connect(DB_NAME)

    con.execute("""
        INSERT OR IGNORE INTO users
        (user_id, first_name, username, created_at)
        VALUES (?, ?, ?, ?)
    """, (
        user.id,
        user.first_name or "",
        user.username or "",
        int(time.time())
    ))

    con.commit()
    con.close()


def main_menu():

    keyboard = [
        [
            KeyboardButton("🩷 چت با کله صورتی"),
            KeyboardButton("🤝 حالت رفیق"),
        ],
        [
            KeyboardButton("🌐 مترجم"),
            KeyboardButton("✍️ دستیار"),
        ],
        [
            KeyboardButton("📚 تقلب حلاله"),
            KeyboardButton("🩺 کمک درمانی"),
        ],
        [
            KeyboardButton("🔤 فونت ساز"),
            KeyboardButton("😂 جوک و فان"),
        ],
        [
            KeyboardButton("🪄 ابزارهای کله صورتی"),
            KeyboardButton("🎮 بازی و سرگرمی"),
        ],
        [
            KeyboardButton("🧹 پاک کردن حافظه"),
        ],
    ]

    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )


def tools_menu():

    keyboard = [
        [
            KeyboardButton("📝 خلاصه‌ساز"),
            KeyboardButton("✍️ بازنویسی متن"),
        ],
        [
            KeyboardButton("💡 ایده‌پرداز"),
            KeyboardButton("📚 حل مسئله"),
        ],
        [
            KeyboardButton("🔤 اصلاح متن"),
            KeyboardButton("🌤️ آب‌وهوا"),
        ],
        [
            KeyboardButton("💱 تبدیل ارز"),
            KeyboardButton("📍 اطلاعات مکان"),
        ],
        [
            KeyboardButton("💵 قیمت دلار"),
            KeyboardButton("🪙 قیمت طلا"),
        ],
        [
            KeyboardButton("🎤 ویس → متن"),
            KeyboardButton("🔙 بازگشت"),
        ],
    ]

    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )


def back_menu():

    return ReplyKeyboardMarkup(
        [[KeyboardButton("🔙 بازگشت")]],
        resize_keyboard=True
    )


async def groq_chat(prompt, user_id=None, system_prompt=None):

    messages = []

    if system_prompt:

        messages.append({
            "role": "system",
            "content": system_prompt
        })

    if user_id and memory[user_id]:

        for item in memory[user_id][-12:]:

            role = item["role"]

            if role == "model":
                role = "assistant"

            messages.append({
                "role": role,
                "content": item["text"]
            })

    messages.append({
        "role": "user",
        "content": prompt
    })

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "llama-3.3-70b-versatile",
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 2048
    }

    async with httpx.AsyncClient(timeout=90) as client:

        response = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=data
        )

    if response.status_code != 200:

        raise Exception(
            response.text[:1500]
        )

    return response.json()[
        "choices"
    ][0]["message"]["content"]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    register_user(
        update.effective_user
    )

    user_id = update.effective_user.id

    modes[user_id] = "pink"

    await update.message.reply_text(
        "🩷 سلام! به کله صورتی خوش اومدی 😎\n\n"
        "هر چیزی می‌خوای بپرس یا از منوی زیر استفاده کن:",
        reply_markup=main_menu()
    )


async def clear_memory(update, context):

    user_id = update.effective_user.id

    memory[user_id].clear()

    await update.message.reply_text(
        "🧹 حافظه مکالمه پاک شد. 🩷",
        reply_markup=main_menu()
    )


async def friend(update, context):

    user_id = update.effective_user.id

    friend_mode[user_id] = not friend_mode[user_id]

    if friend_mode[user_id]:

        await update.message.reply_text(
            "🤝 حالت رفیق فعال شد! 🩷😎\n\n"
            "از این به بعد صمیمی‌تر و با ایموجی جواب می‌دم.",
            reply_markup=main_menu()
        )

    else:

        await update.message.reply_text(
            "🤝 حالت رفیق خاموش شد.",
            reply_markup=main_menu()
        )


async def pink_chat(update, context):

    user_id = update.effective_user.id
    text = update.message.text

    system = """
تو «کله صورتی» هستی؛ یک دستیار هوش مصنوعی فارسی‌زبان.
پاسخ‌ها را واضح، مفید، دوستانه و محترمانه بده.
اگر حالت رفیق فعال است، صمیمی و با ایموجی صحبت کن.
در مسائل پزشکی تشخیص قطعی نده و اطلاعات عمومی و ایمن ارائه کن.
در مسائل درسی آموزش مرحله‌به‌مرحله بده.
"""

    if friend_mode[user_id]:

        system += """
با کاربر مثل یک رفیق خوب و صمیمی صحبت کن.
لحن خشک نباشد و از ایموجی مناسب استفاده کن.
"""

    answer = await groq_chat(
        text,
        user_id,
        system
    )

    memory[user_id].append({
        "role": "user",
        "text": text
    })

    memory[user_id].append({
        "role": "model",
        "text": answer
    })

    memory[user_id] = memory[user_id][-12:]

    await update.message.reply_text(
        answer
    )


FONT_STYLES = {
    "bold": {
        "A":"𝗔","B":"𝗕","C":"𝗖","D":"𝗗","E":"𝗘",
        "F":"𝗙","G":"𝗚","H":"𝗛","I":"𝗜","J":"𝗝",
        "K":"𝗞","L":"𝗟","M":"𝗠","N":"𝗡","O":"𝗢",
        "P":"𝗣","Q":"𝗤","R":"𝗥","S":"𝗦","T":"𝗧",
        "U":"𝗨","V":"𝗩","W":"𝗪","X":"𝗫","Y":"𝗬",
        "Z":"𝗭",

        "a":"𝗮","b":"𝗯","c":"𝗰","d":"𝗱","e":"𝗲",
        "f":"𝗳","g":"𝗴","h":"𝗵","i":"𝗶","j":"𝗷",
        "k":"𝗸","l":"𝗹","m":"𝗺","n":"𝗻","o":"𝗼",
        "p":"𝗽","q":"𝗾","r":"𝗿","s":"𝘀","t":"𝘁",
        "u":"𝘂","v":"𝘃","w":"𝘄","x":"𝘅","y":"𝘆",
        "z":"𝘇"
    },

    "italic": {
        "A":"𝘈","B":"𝘉","C":"𝘊","D":"𝘋","E":"𝘌",
        "F":"𝘍","G":"𝘎","H":"𝘏","I":"𝘐","J":"𝘑",
        "K":"𝘒","L":"𝘓","M":"𝘔","N":"𝘕","O":"𝘖",
        "P":"𝘗","Q":"𝘘","R":"𝘙","S":"𝘚","T":"𝘛",
        "U":"𝘜","V":"𝘝","W":"𝘞","X":"𝘟","Y":"𝘠",
        "Z":"𝘡",

        "a":"𝘢","b":"𝘣","c":"𝘤","d":"𝘥","e":"𝘦",
        "f":"𝘧","g":"𝘨","h":"𝘩","i":"𝘪","j":"𝘫",
        "k":"𝘬","l":"𝘭","m":"𝘮","n":"𝘯","o":"𝘰",
        "p":"𝘱","q":"𝘲","r":"𝘳","s":"𝘴","t":"𝘵",
        "u":"𝘶","v":"𝘷","w":"𝘸","x":"𝘹","y":"𝘺",
        "z":"𝘻"
    }
}


def convert_font(text, style):

    table = FONT_STYLES.get(
        style,
        {}
    )

    return "".join(
        table.get(
            char,
            char
        )
        for char in text
    )


async def font_maker(update, context):

    text = update.message.text

    bold = convert_font(
        text,
        "bold"
    )

    italic = convert_font(
        text,
        "italic"
    )

    await update.message.reply_text(
        "🔤 فونت ساز\n\n"
        f"1️⃣ معمولی:\n{text}\n\n"
        f"2️⃣ ضخیم:\n{bold}\n\n"
        f"3️⃣ ایتالیک:\n{italic}"
    )


JOKES = [
    "😂 معلم گفت چرا مشقت رو ننوشتی؟ گفت چون خودکارم امروز مرخصی بود!",
    "🤣 چرا کتاب ریاضی ناراحته؟ چون همیشه پر از مسئله‌ست!",
    "😂 به کامپیوتر گفتم چرا کندی؟ گفت دارم فکر می‌کنم!",
    "😎 وای‌فای قطع شد؛ خانواده بالاخره همدیگه رو دیدن!",
]


async def joke(update, context):

    await update.message.reply_text(
        random.choice(JOKES)
    )


async def weather_start(update, context):

    modes[
        update.effective_user.id
    ] = "weather_city"

    await update.message.reply_text(
        "🌤️ اسم شهر رو بفرست.\n\n"
        "مثلاً:\n"
        "تهران",
        reply_markup=back_menu()
    )


async def get_weather(update, context):

    city = update.message.text.strip()

    try:

        async with httpx.AsyncClient(
            timeout=30
        ) as client:

            geo = await client.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={
                    "name": city,
                    "count": 1,
                    "language": "fa",
                    "format": "json"
                }
            )

            data = geo.json()

            if not data.get("results"):

                await update.message.reply_text(
                    "❌ شهر پیدا نشد."
                )

                return

            place = data["results"][0]

            result = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": place["latitude"],
                    "longitude": place["longitude"],
                    "current":
                        "temperature_2m,"
                        "relative_humidity_2m,"
                        "wind_speed_10m"
                }
            )

            current = result.json()["current"]

        await update.message.reply_text(
            f"🌤️ آب‌وهوای {place['name']}\n\n"
            f"🌡️ دما: "
            f"{current['temperature_2m']}°C\n"
            f"💧 رطوبت: "
            f"{current['relative_humidity_2m']}%\n"
            f"💨 باد: "
            f"{current['wind_speed_10m']} km/h"
        )

    except Exception as e:

        await update.message.reply_text(
            "❌ خطا در دریافت آب‌وهوا:\n\n"
            + str(e)[:700]
        )


async def currency_start(update, context):

    modes[
        update.effective_user.id
    ] = "currency"

    await update.message.reply_text(
        "💱 مقدار و ارزها رو این‌طوری بفرست:\n\n"
        "100 USD EUR\n\n"
        "یعنی 100 دلار آمریکا به یورو.",
        reply_markup=back_menu()
    )


async def currency_convert(update, context):

    try:

        parts = update.message.text.upper().split()

        if len(parts) != 3:
            raise ValueError

        amount = float(parts[0])
        base = parts[1]
        target = parts[2]

        async with httpx.AsyncClient(
            timeout=30
        ) as client:

            result = await client.get(
                f"https://api.frankfurter.dev/v2/rate/"
                f"{base}/{target}"
            )

        if result.status_code != 200:
            raise ValueError

        data = result.json()

        value = (
            amount *
            float(data["rate"])
        )

        await update.message.reply_text(
            f"💱 نتیجه:\n\n"
            f"{amount:g} {base} ≈ "
            f"{value:.2f} {target}\n\n"
            "⚠️ این نرخ ممکن است با نرخ بازار متفاوت باشد."
        )

    except Exception:

        await update.message.reply_text(
            "❌ فرمت اشتباهه.\n\n"
            "مثال:\n"
            "100 USD EUR"
        )


async def location_start(update, context):

    modes[
        update.effective_user.id
    ] = "location"

    await update.message.reply_text(
        "📍 نام شهر یا مکان رو بفرست.",
        reply_markup=back_menu()
    )


async def get_location(update, context):

    place_name = update.message.text.strip()

    try:

        async with httpx.AsyncClient(
            timeout=30
        ) as client:

            result = await client.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={
                    "name": place_name,
                    "count": 3,
                    "language": "fa",
                    "format": "json"
                }
            )

            data = result.json()

        results = data.get(
            "results",
            []
        )

        if not results:

            await update.message.reply_text(
                "❌ مکان پیدا نشد."
            )

            return

        output = [
            "📍 نتایج پیدا شده:"
        ]

        for place in results:

            output.append(
                f"\n• {place.get('name', '-')}"
                f" — {place.get('country', '-')}"
                f"\nمختصات: "
                f"{place.get('latitude')}, "
                f"{place.get('longitude')}"
            )

        await update.message.reply_text(
            "\n".join(output)
        )

    except Exception as e:

        await update.message.reply_text(
            "❌ خطا:\n\n"
            + str(e)[:700]
        )


async def ai_tool(update, mode):

    prompts = {

        "translator":
            "متن کاربر را ترجمه کن. "
            "اگر زبان مقصد مشخص نیست، بپرس.",

        "assistant":
            "به عنوان یک دستیار نوشتاری "
            "دقیق و کاربردی کمک کن.",

        "study":
            "مثل یک معلم صبور، "
            "سؤال درسی را مرحله‌به‌مرحله توضیح بده.",

        "health":
            "اطلاعات عمومی و آموزشی درباره سلامت بده. "
            "تشخیص قطعی نده و برای شرایط جدی مراجعه به متخصص را پیشنهاد کن.",

        "summary":
            "متن را کوتاه، دقیق و منظم خلاصه کن.",

        "rewrite":
            "متن را روان، طبیعی و مرتب بازنویسی کن.",

        "ideas":
            "برای درخواست کاربر چند ایده خلاقانه و کاربردی بده.",

        "solve":
            "مسئله را مرحله‌به‌مرحله حل و توضیح بده.",

        "correct":
            "غلط‌های املایی، نگارشی و جمله‌بندی متن را اصلاح کن."
    }

    answer = await groq_chat(
        update.message.text,
        None,
        prompts[mode]
    )

    await update.message.reply_text(
        answer
    )


async def message_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if (
        not update.message
        or not update.message.text
    ):
        return

    register_user(
        update.effective_user
    )

    user_id = update.effective_user.id
    text = update.message.text

    if text == "🔙 بازگشت":

        modes[user_id] = "pink"

        await update.message.reply_text(
            "🏠 برگشتیم به منوی اصلی.",
            reply_markup=main_menu()
        )

        return

    if text == "🩷 چت با کله صورتی":

        modes[user_id] = "pink"

        await update.message.reply_text(
            "🩷 بگو ببینم چی تو ذهنته؟ 😎",
            reply_markup=back_menu()
        )

        return

    if text == "🤝 حالت رفیق":

        await friend(
            update,
            context
        )

        return

    if text == "🧹 پاک کردن حافظه":

        await clear_memory(
            update,
            context
        )

        return

    if text == "🪄 ابزارهای کله صورتی":

        modes[user_id] = "tools"

        await update.message.reply_text(
            "🪄 ابزارهای کله صورتی:",
            reply_markup=tools_menu()
        )

        return

    if text == "🔤 فونت ساز":

        modes[user_id] = "font"

        await update.message.reply_text(
            "🔤 متنت رو بفرست تا فونت‌سازی کنم.",
            reply_markup=back_menu()
        )

        return

    if text == "😂 جوک و فان":

        await joke(
            update,
            context
        )

        return

    if text == "🌤️ آب‌وهوا":

        await weather_start(
            update,
            context
        )

        return

    if text == "💱 تبدیل ارز":

        await currency_start(
            update,
            context
        )

        return

    if text == "📍 اطلاعات مکان":

        await location_start(
            update,
            context
        )

        return

    if text == "💵 قیمت دلار":

        await update.message.reply_text(
            "💵 قیمت لحظه‌ای دلار ایران "
            "در این نسخه به API معتبر بازار ایران وصل نشده.\n\n"
            "اگر API مورداعتماد داشته باشی "
            "می‌تونیم وصلش کنیم."
        )

        return

    if text == "🪙 قیمت طلا":

        await update.message.reply_text(
            "🪙 قیمت لحظه‌ای طلا در این نسخه "
            "به API معتبر بازار ایران وصل نشده.\n\n"
            "با یک API معتبر می‌شه اضافه‌اش کرد."
        )

        return

    if text == "🎤 ویس → متن":

        await update.message.reply_text(
            "🎤 ویس یا فایل صوتی رو بفرست.\n\n"
            "تبدیل واقعی ویس به متن هنوز به "
            "سرویس Speech-to-Text وصل نشده."
        )

        return

    ai_modes = {

        "🌐 مترجم":
            "translator",

        "✍️ دستیار":
            "assistant",

        "📚 تقلب حلاله":
            "study",

        "🩺 کمک درمانی":
            "health",

        "📝 خلاصه‌ساز":
            "summary",

        "✍️ بازنویسی متن":
            "rewrite",

        "💡 ایده‌پرداز":
            "ideas",

        "📚 حل مسئله":
            "solve",

        "🔤 اصلاح متن":
            "correct"
    }

    if text in ai_modes:

        modes[user_id] = ai_modes[text]

        messages = {

            "translator":
                "🌐 مترجم فعال شد.\n\n"
                "متنت رو بفرست.",

            "assistant":
                "✍️ دستیار آماده است.\n\n"
                "درخواستت رو بفرست.",

            "study":
                "📚 سؤال درسی‌ات رو بفرست.",

            "health":
                "🩺 سؤال عمومی سلامتت رو بفرست.",

            "summary":
                "📝 متنی که می‌خوای خلاصه بشه رو بفرست.",

            "rewrite":
                "✍️ متن رو بفرست تا بازنویسی کنم.",

            "ideas":
                "💡 موضوعت رو بفرست تا ایده بدم.",

            "solve":
                "📚 مسئله‌ات رو بفرست.",

            "correct":
                "🔤 متن رو بفرست تا اصلاحش کنم."
        }

        await update.message.reply_text(
            messages[modes[user_id]],
            reply_markup=back_menu()
        )

        return

    if modes[user_id] == "font":

        await font_maker(
            update,
            context
        )

        return

    if modes[user_id] == "weather_city":

        await get_weather(
            update,
            context
        )

        modes[user_id] = "tools"

        return

    if modes[user_id] == "currency":

        await currency_convert(
            update,
            context
        )

        modes[user_id] = "tools"

        return

    if modes[user_id] == "location":

        await get_location(
            update,
            context
        )

        modes[user_id] = "tools"

        return

    if modes[user_id] in set(
        ai_modes.values()
    ):

        try:

            await ai_tool(
                update,
                modes[user_id]
            )

        except Exception as e:

            await update.message.reply_text(
                "❌ خطای هوش مصنوعی:\n\n"
                + str(e)[:1000]
            )

        return

    if modes[user_id] == "pink":

        try:

            await pink_chat(
                update,
                context
            )

        except Exception as e:

            await update.message.reply_text(
                "❌ خطای هوش مصنوعی:\n\n"
                + str(e)[:1000]
            )

        return

    await update.message.reply_text(
        "از منوی ربات یک گزینه انتخاب کن 👇",
        reply_markup=main_menu()
    )


async def error_handler(
    update,
    context
):

    print(
        "BOT ERROR:",
        repr(context.error)
    )


def main():

    init_db()

    app = (
        Application
        .builder()
        .token(BOT_TOKEN)
        .build()
    )

    app.add_handler(
        CommandHandler(
            "start",
            start
        )
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT
            & ~filters.COMMAND,
            message_handler
        )
    )

    app.add_error_handler(
        error_handler
    )

    print(
        "🩷 Pink Head AI Bot is running..."
    )

    app.run_polling(
        drop_pending_updates=True
    )


if __name__ == "__main__":
    main()
