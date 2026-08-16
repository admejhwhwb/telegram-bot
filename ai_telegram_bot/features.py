import httpx


async def ai_feature(update, groq_chat, modes, mode):
    user_id = update.effective_user.id
    text = update.message.text

    prompts = {
        "translator": """
تو مترجم حرفه‌ای هستی.
متن کاربر را به زبان مقصد ترجمه کن.
اگر زبان مقصد مشخص نیست، از کاربر بپرس.
""",

        "assistant": """
تو یک دستیار نوشتاری هستی.
برای نوشتن متن، ایده، کپشن، پیام و کارهای نوشتاری کمک کن.
""",

        "study": """
تو یک معلم صبور هستی.
سؤال درسی را مرحله‌به‌مرحله و ساده توضیح بده.
""",

        "health": """
اطلاعات عمومی و آموزشی درباره سلامت ارائه کن.
تشخیص قطعی نده و برای موارد جدی توصیه به مراجعه به متخصص کن.
"""
    }

    answer = await groq_chat(
        text,
        None,
        prompts[mode]
    )

    await update.message.reply_text(answer)


async def weather(update):
    city = update.message.text

    try:
        async with httpx.AsyncClient(timeout=30) as client:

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

            weather_data = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": place["latitude"],
                    "longitude": place["longitude"],
                    "current": (
                        "temperature_2m,"
                        "relative_humidity_2m,"
                        "wind_speed_10m"
                    )
                }
            )

            current = weather_data.json()["current"]

        await update.message.reply_text(
            f"🌤️ آب‌وهوای {place['name']}\n\n"
            f"🌡️ دما: {current['temperature_2m']}°C\n"
            f"💧 رطوبت: {current['relative_humidity_2m']}%\n"
            f"💨 باد: {current['wind_speed_10m']} km/h"
        )

    except Exception as e:

        await update.message.reply_text(
            "❌ خطا در دریافت آب‌وهوا:\n"
            + str(e)[:500]
        )


async def currency(update):
    text = update.message.text

    try:
        parts = text.upper().split()

        if len(parts) != 3:
            raise ValueError

        amount = float(parts[0])
        base = parts[1]
        target = parts[2]

        async with httpx.AsyncClient(timeout=30) as client:

            response = await client.get(
                f"https://api.frankfurter.dev/v2/rate/"
                f"{base}/{target}"
            )

        if response.status_code != 200:
            raise ValueError

        data = response.json()

        result = amount * data["rate"]

        await update.message.reply_text(
            f"💱 نتیجه:\n\n"
            f"{amount:g} {base} = "
            f"{result:.2f} {target}"
        )

    except Exception:

        await update.message.reply_text(
            "❌ فرمت اشتباهه.\n\n"
            "مثال:\n"
            "100 USD EUR"
        )
