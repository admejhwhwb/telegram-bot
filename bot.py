import asyncio
import base64
import html
import json
import os
import random
import re

import requests
from telegram import Bot


# ==========================================
# SETTINGS
# ==========================================

BOT_TOKEN = "8738686937:AAEygN58s-pfvigXl3GpO7AI4VKrWrZUz7E"

GROUP_ID = "@finder_config"

SUB_URL = "https://www.v2nodes.com/subscriptions/country/all/?key=B128D8B15704493"

BOT_NAME = "@ByteTunnel"

# 10 minutes
CHECK_INTERVAL = 600

DATABASE_FILE = "sent_configs.json"


# ==========================================
# FLAGS
# ==========================================

FLAGS = [
    "🇺🇸", "🇩🇪", "🇳🇱", "🇫🇷",
    "🇬🇧", "🇨🇦", "🇯🇵", "🇸🇬",
    "🇫🇮", "🇸🇪", "🇳🇴", "🇨🇭",
    "🇮🇹", "🇪🇸", "🇦🇺", "🇦🇹",
    "🇧🇪", "🇵🇱", "🇷🇴", "🇹🇷"
]


# ==========================================
# DATABASE
# ==========================================

def load_database():

    if not os.path.exists(DATABASE_FILE):
        return set()

    try:
        with open(
            DATABASE_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            data = json.load(f)

        return set(data)

    except Exception:
        return set()


def save_database(data):

    with open(
        DATABASE_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            list(data),
            f,
            ensure_ascii=False,
            indent=2
        )


sent_configs = load_database()


# ==========================================
# DOWNLOAD SUB
# ==========================================

def download_subscription():

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(
        SUB_URL,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    return response.text.strip()


# ==========================================
# BASE64 DECODER
# ==========================================

def decode_base64(text):

    # متن خام
    original = text.strip()

    # حذف فاصله‌ها و خط‌های اضافی
    cleaned = "".join(
        original.split()
    )

    try:

        # اضافه کردن padding
        cleaned += "=" * (
            -len(cleaned) % 4
        )

        decoded = base64.b64decode(
            cleaned,
            validate=False
        )

        result = decoded.decode(
            "utf-8",
            errors="ignore"
        )

        # اگر نتیجه شبیه کانفیگ بود
        if (
            "vless://" in result
            or "trojan://" in result
            or "ss://" in result
        ):
            return result

    except Exception:
        pass

    # اگر Base64 نبود
    return original


# ==========================================
# EXTRACT CONFIGS
# ==========================================

def extract_configs(text):

    decoded = decode_base64(text)

    configs = []

    # VLESS
    vless_configs = re.findall(
        r"vless://[^\s<>'\"]+",
        decoded,
        flags=re.IGNORECASE
    )

    # Trojan
    trojan_configs = re.findall(
        r"trojan://[^\s<>'\"]+",
        decoded,
        flags=re.IGNORECASE
    )

    # Shadowsocks
    ss_configs = re.findall(
        r"ss://[^\s<>'\"]+",
        decoded,
        flags=re.IGNORECASE
    )

    configs.extend(vless_configs)
    configs.extend(trojan_configs)
    configs.extend(ss_configs)

    # حذف موارد تکراری
    unique_configs = []

    for config in configs:

        config = config.strip()

        if config and config not in unique_configs:
            unique_configs.append(config)

    return unique_configs


# ==========================================
# CLEAN CONFIG NAME
# ==========================================

def clean_config(config):

    # حذف اسم اصلی بعد از #
    if "#" in config:
        config = config.split("#", 1)[0]

    return config.strip()


# ==========================================
# CREATE MESSAGE
# ==========================================

def create_message(config):

    flag = random.choice(FLAGS)

    # Escape برای HTML
    safe_config = html.escape(config)

    return (
        f"{flag} <b>{BOT_NAME}</b>\n"
        f"<code>{safe_config}</code>"
    )


# ==========================================
# SEND
# ==========================================

async def send_config(bot, config):

    message = create_message(config)

    await bot.send_message(
        chat_id=GROUP_ID,
        text=message,
        parse_mode="HTML"
    )


# ==========================================
# CHECK SUB
# ==========================================

async def check_subscription(bot):

    global sent_configs

    try:

        print()
        print("------------------------------")
        print("Checking subscription...")

        raw_sub = await asyncio.to_thread(
            download_subscription
        )

        print(
            f"Downloaded: {len(raw_sub)} characters"
        )

        configs = extract_configs(
            raw_sub
        )

        print(
            f"Found {len(configs)} configs."
        )

        if not configs:

            print(
                "No configs found."
            )

            return

        new_configs = []

        for config in configs:

            clean = clean_config(
                config
            )

            if not clean:
                continue

            if clean in sent_configs:
                continue

            if clean in new_configs:
                continue

            new_configs.append(clean)

        print(
            f"New configs: {len(new_configs)}"
        )

        # ارسال فقط جدیدها
        for config in new_configs:

            try:

                await send_config(
                    bot,
                    config
                )

                sent_configs.add(
                    config
                )

                save_database(
                    sent_configs
                )

                print(
                    "Sent:",
                    config[:80]
                )

                # فاصله بین پیام‌ها
                await asyncio.sleep(2)

            except Exception as error:

                print(
                    "Send error:",
                    error
                )

        print("------------------------------")

    except requests.RequestException as error:

        print(
            "Subscription request error:",
            error
        )

    except Exception as error:

        print(
            "Unexpected error:",
            error
        )


# ==========================================
# MAIN
# ==========================================

async def main():

    bot = Bot(
        token=BOT_TOKEN
    )

    print("================================")
    print("       ByteTunnel Config Bot")
    print("================================")
    print(f"Group: {GROUP_ID}")
    print("Interval: 10 minutes")
    print("Supported: VLESS / Trojan / SS")
    print("Bot is running...")
    print("================================")

    while True:

        await check_subscription(
            bot
        )

        print(
            "Next check in 10 minutes..."
        )

        await asyncio.sleep(
            CHECK_INTERVAL
        )


# ==========================================
# START
# ==========================================

if __name__ == "__main__":

    try:

        asyncio.run(main())

    except KeyboardInterrupt:

        print()
        print("Bot stopped.")
