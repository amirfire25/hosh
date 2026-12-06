
import logging
import random
import re
import time
import ast
import operator

from collections import defaultdict, deque

from telegram import Update
from telegram.constants import ChatType
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# =====================================================
# CONFIGURATION
# =====================================================

# توکن ربات را اینجا قرار بده
BOT_TOKEN = "9096028943:AAEvrT6hOjQCDO8o2JeHkkOUpoD8t4i08C4"

BOT_NAME = "آریا"

# all = پاسخ به تمام پیام‌ها
# mention = فقط با منشن یا ریپلای
REPLY_MODE = "all"

# تنظیم شخصیت
PERSONALITY = "friendly"

# میزان شوخ‌طبعی
HUMOR = 65

# میزان صمیمیت
FRIENDLINESS = 90

# میزان طول پاسخ
RESPONSE_LENGTH = 3

# حافظه موقت گروه
GROUP_MEMORY_LIMIT = 100

# حافظه موقت هر شخص
USER_MEMORY_LIMIT = 40

# فاصله پاسخ‌ها
COOLDOWN = 1

# فعال بودن حافظه
MEMORY_ENABLED = True

# استفاده از اسم پروفایل
USE_NAMES = True

# تنوع پاسخ‌ها
VARIETY = True

# =====================================================
# LOGGING
# =====================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# =====================================================
# MEMORY (RAM ONLY)
# =====================================================

group_memory = defaultdict(
    lambda: deque(maxlen=GROUP_MEMORY_LIMIT)
)

user_memory = defaultdict(
    lambda: deque(maxlen=USER_MEMORY_LIMIT)
)

user_names = {}

last_response = {}

# =====================================================
# RESPONSES
# =====================================================

RESPONSES = {
    "سلام": [
        "سلام {name} 😂❤️",
        "سلام به روی ماهت!",
        "عه {name} اومد!",
        "سلام! چه خبر؟",
        "درود بر تو!"
    ],

    "خوبی": [
        "من خوبم، تو چطوری {name}؟",
        "فعلاً که همه چی روبراهه 😂",
        "عالی‌ام، تو چه خبر؟",
        "خوبم، ممنون که پرسیدی ❤️"
    ],

    "چطوری": [
        "خوبم، تو چطوری؟",
        "بهتر از دیروز 😂",
        "فعلاً دارم با شما گپ می‌زنم!",
        "خوبم، چه خبر؟"
    ],

    "خداحافظ": [
        "فعلاً {name}، مراقب خودت باش ❤️",
        "بای بای 😂",
        "خداحافظ، به سلامت!"
    ],

    "مرسی": [
        "قربونت!",
        "خواهش می‌کنم ❤️",
        "کاری نکردم!"
    ],

    "ممنون": [
        "خواهش می‌کنم!",
        "قابلی نداشت ❤️",
        "در خدمتم!"
    ],

    "خنده": [
        "😂😂😂",
        "چیه مگه؟",
        "خنده‌هات واگیر داره!"
    ],

    "حوصله": [
        "بیا یه بحث جالب راه بندازیم!",
        "چه موضوعی دوست داری؟",
        "من که همیشه آماده گپم 😂"
    ],

    "شب بخیر": [
        "شب تو هم بخیر ❤️",
        "خواب‌های خوب ببینی!",
        "شب خوش {name}!"
    ],

    "صبح بخیر": [
        "صبح تو هم بخیر ❤️",
        "امیدوارم روز خوبی داشته باشی!",
        "صبح بخیر!"
    ],

    "کی هستی": [
        "من {bot} هستم، هوش مصنوعی اختصاصی این گروه!",
        "اسمم {bot}ـه 😂"
    ],

    "چه خبر": [
        "سلامتی! تو چه خبر؟",
        "خبر خاصی نیست، شما بگید 😂",
        "همه چی آرومه!"
    ],

    "چرا": [
        "سؤال خوبیه! بیشتر توضیح بده.",
        "بستگی به شرایط داره.",
        "منظورت دقیقاً چیه؟"
    ],

    "دوست": [
        "رفاقت چیز قشنگیه ❤️",
        "دوست خوب نعمته!"
    ],

    "خسته": [
        "یه استراحت کوچیک بد نیست.",
        "امیدوارم زودتر سرحال بشی ❤️"
    ],

    "خوب": [
        "چه عالی!",
        "پس اوضاع روبراهه 😂"
    ],

    "بد": [
        "امیدوارم بهتر بشه ❤️",
        "چی شده؟"
    ]
}

# =====================================================
# KNOWLEDGE
# =====================================================

KNOWLEDGE = {
    "پایتون": "پایتون یک زبان برنامه‌نویسی سطح بالا و چندمنظوره است.",
    "تلگرام": "تلگرام یک پیام‌رسان با قابلیت ساخت گروه، کانال و ربات است.",
    "هوش مصنوعی": "هوش مصنوعی شاخه‌ای از علوم کامپیوتر برای ساخت سیستم‌های هوشمند است.",
    "کامپیوتر": "کامپیوتر دستگاهی برای پردازش اطلاعات و اجرای برنامه‌هاست.",
    "اینترنت": "اینترنت شبکه‌ای جهانی برای ارتباط میان دستگاه‌هاست.",
    "ماه": "ماه تنها قمر طبیعی زمین است.",
    "زمین": "زمین سومین سیاره منظومه شمسی است.",
    "خورشید": "خورشید ستاره مرکز منظومه شمسی است.",
    "پایتخت ایران": "پایتخت ایران تهران است.",
    "پایتخت آلمان": "پایتخت آلمان برلین است.",
    "پایتخت فرانسه": "پایتخت فرانسه پاریس است.",
    "پایتخت ژاپن": "پایتخت ژاپن توکیو است.",
    "پایتخت انگلیس": "پایتخت بریتانیا لندن است.",
    "پایتخت ایتالیا": "پایتخت ایتالیا رم است.",
    "پایتخت ترکیه": "پایتخت ترکیه آنکارا است."
}

# =====================================================
# TEXT PROCESSING
# =====================================================

def normalize(text):

    text = text.lower()

    replacements = {
        "ي": "ی",
        "ك": "ک",
        "أ": "ا",
        "إ": "ا",
        "\u200c": " ",
        "ۀ": "ه",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = re.sub(r"[!؟?.,،؛:]+", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def get_name(user):

    if not USE_NAMES:
        return "دوست"

    return user.first_name or "دوست"


# =====================================================
# MEMORY FUNCTIONS
# =====================================================

def remember(chat_id, user_id, name, message):

    if not MEMORY_ENABLED:
        return

    group_memory[chat_id].append({
        "user_id": user_id,
        "name": name,
        "message": message,
        "time": time.time()
    })

    user_memory[(chat_id, user_id)].append(message)

    user_names[(chat_id, user_id)] = name


def get_history(chat_id, user_id):

    if not MEMORY_ENABLED:
        return "حافظه غیرفعال است."

    group = list(group_memory[chat_id])

    personal = list(user_memory[(chat_id, user_id)])

    result = []

    for item in group[-15:]:
        result.append(
            f"{item['name']}: {item['message']}"
        )

    return (
        "مکالمات اخیر گروه:\n"
        + "\n".join(result)
        + "\nپیام‌های اخیر کاربر:\n"
        + "\n".join(personal[-10:])
    )


# =====================================================
# SAFE MATH
# =====================================================

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}


def evaluate(node):

    if isinstance(node, ast.Expression):
        return evaluate(node.body)

    if isinstance(node, ast.Constant):
        if type(node.value) in (int, float):
            if abs(node.value) <= 10**12:
                return node.value

    if isinstance(node, ast.UnaryOp):
        op = OPERATORS.get(type(node.op))
        if op:
            return op(evaluate(node.operand))

    if isinstance(node, ast.BinOp):

        op = OPERATORS.get(type(node.op))

        if op:

            left = evaluate(node.left)
            right = evaluate(node.right)

            if abs(left) > 10**12 or abs(right) > 10**12:
                raise ValueError()

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError()

            return op(left, right)

    raise ValueError()


def detect_math(text):

    text = text.translate(
        str.maketrans(
            "۰۱۲۳۴۵۶۷۸۹",
            "0123456789"
        )
    )

    text = text.translate(
        str.maketrans(
            "٠١٢٣٤٥٦٧٨٩",
            "0123456789"
        )
    )

    if not re.fullmatch(
        r"[0-9+\-*/().%\s]+",
        text
    ):
        return None

    try:

        if len(text) > 100:
            return None

        tree = ast.parse(text, mode="eval")

        answer = evaluate(tree)

        if isinstance(answer, float) and answer.is_integer():
            answer = int(answer)

        return f"جواب میشه: {answer} 😎"

    except Exception:
        return None


# =====================================================
# INTELLIGENCE ENGINE
# =====================================================

def generate_response(text, user, chat_id):

    name = get_name(user)

    normalized = normalize(text)

    if not normalized:
        return None

    # ریاضی
    math_answer = detect_math(normalized)

    if math_answer:
        return math_answer

    # دانش عمومی
    for keyword, answer in KNOWLEDGE.items():

        if keyword in normalized:
            return answer

    # شناخت اسم
    if "اسم من" in normalized:
        return f"اسم پروفایلت {name} هست 😂"

    # حافظه
    if any(
        word in normalized
        for word in ["یادت", "قبلا", "قبلاً"]
    ):

        history = get_history(
            chat_id,
            user.id
        )

        return (
            f"{name}، این مکالمات اخیر رو به خاطر دارم:\n"
            + history[-1300:]
        )

    # تشخیص موضوع
    for keyword, answers in RESPONSES.items():

        if keyword in normalized:

            answer = random.choice(answers)

            return answer.format(
                name=name,
                bot=BOT_NAME
            )

    # پاسخ عمومی
    if random.randint(1, 100) <= HUMOR:

        jokes = [
            "😂😂 این دیگه از کجا اومد؟",
            "یه لحظه صبر کن دارم فکر می‌کنم!",
            "خب خب، جالب شد!",
            "این گروه بدون شماها چی می‌شد؟ 😂",
            "منم دقیقاً همینو می‌خواستم بگم!",
            "چه خبرها؟"
        ]

        if random.randint(1, 100) <= 40:
            return random.choice(jokes)

    fallback = [
        f"{name}، بیشتر توضیح میدی؟",
        "جالبه! ادامه بده.",
        "نظرت درباره‌ش چیه؟",
        "من دارم گوش میدم 😂",
        "میشه بیشتر توضیح بدی؟",
        "چه جالب!",
        "خب بعدش چی شد؟",
        "منظورت دقیقاً چیه؟",
        "این موضوع جالبیه!",
        "چرا اینطوری فکر می‌کنی؟"
    ]

    return random.choice(fallback)


# =====================================================
# COMMANDS
# =====================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.effective_message.reply_text(
        f"""
سلام! من {BOT_NAME} هستم 🤖

هوش مصنوعی اختصاصی شما.

🧠 حافظه موقت
💬 مکالمه فارسی
😂 شوخی و سرگرمی
📚 اطلاعات عمومی
🧮 محاسبات ریاضی

آماده گفت‌وگو هستم!
"""
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.effective_message.reply_text(
        """
دستورات:

/start شروع
/help راهنما
/memory حافظه اخیر
/forgetme پاک کردن حافظه شخصی
/stats آمار حافظه
"""
    )


async def memory_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    chat_id = update.effective_chat.id

    messages = list(group_memory[chat_id])

    if not messages:
        await update.effective_message.reply_text(
            "هنوز حافظه‌ای ندارم!"
        )
        return

    result = []

    for item in messages[-10:]:

        result.append(
            f"{item['name']}: {item['message']}"
        )

    await update.effective_message.reply_text(
        "🧠 حافظه اخیر:\n\n" + "\n".join(result)
    )


async def forget_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    user_memory.pop((chat_id, user_id), None)

    group_memory[chat_id] = deque(
        (
            item for item in group_memory[chat_id]
            if item["user_id"] != user_id
        ),
        maxlen=GROUP_MEMORY_LIMIT
    )

    await update.effective_message.reply_text(
        "حافظه پیام‌های تو از حافظه فعلی گروه پاک شد."
    )


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    chat_id = update.effective_chat.id

    count = len(group_memory[chat_id])

    users = len([
        key for key in user_names
        if key[0] == chat_id
    ])

    await update.effective_message.reply_text(
        f"""
📊 آمار حافظه

تعداد پیام‌ها: {count}
تعداد کاربران: {users}
حداکثر پیام‌های گروه: {GROUP_MEMORY_LIMIT}
حداکثر پیام‌های شخصی: {USER_MEMORY_LIMIT}
"""
    )


# =====================================================
# MESSAGE HANDLER
# =====================================================

async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    message = update.effective_message
    user = update.effective_user
    chat = update.effective_chat

    if not message or not message.text:
        return

    if not user or user.is_bot:
        return

    if chat.type not in (
        ChatType.PRIVATE,
        ChatType.GROUP,
        ChatType.SUPERGROUP
    ):
        return

    text = message.text.strip()

    if not text or text.startswith("/"):
        return

    # حافظه
    remember(
        chat.id,
        user.id,
        get_name(user),
        text
    )

    # در حالت منشن، گروه نیاز به منشن دارد
    if REPLY_MODE == "mention" and chat.type != ChatType.PRIVATE:

        bot_username = context.bot_data.get(
            "bot_username",
            ""
        )

        mentioned = (
            f"@{bot_username}".lower() in text.lower()
            if bot_username else False
        )

        replied = (
            message.reply_to_message is not None
            and message.reply_to_message.from_user is not None
            and message.reply_to_message.from_user.id == context.bot.id
        )

        if not mentioned and not replied:
            return

    # محدودیت پاسخ
    now = time.time()

    previous = last_response.get(chat.id, 0)

    if now - previous < COOLDOWN:
        return

    last_response[chat.id] = now

    try:

        await context.bot.send_chat_action(
            chat_id=chat.id,
            action="typing"
        )

        answer = generate_response(
            text,
            user,
            chat.id
        )

        if answer:

            await message.reply_text(
                answer[:4000],
                do_quote=True
            )

            remember(
                chat.id,
                context.bot.id,
                BOT_NAME,
                answer
            )

    except Exception:

        logger.exception("Message error")


# =====================================================
# BOT INITIALIZATION
# =====================================================

async def post_init(application):

    me = await application.bot.get_me()

    application.bot_data["bot_username"] = me.username

    logger.info(
        "Bot is online: @%s",
        me.username
    )


def main():

    if not BOT_TOKEN or BOT_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN":
        raise RuntimeError(
            "توکن تلگرام را در main.py وارد کن!"
        )

    application = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .build()
    )

    application.add_handler(
        CommandHandler("start", start)
    )

    application.add_handler(
        CommandHandler("help", help_command)
    )

    application.add_handler(
        CommandHandler("memory", memory_command)
    )

    application.add_handler(
        CommandHandler("forgetme", forget_command)
    )

    application.add_handler(
        CommandHandler("stats", stats_command)
    )

    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            message_handler
        )
    )

    logger.info("Starting AI Group Bot...")

    application.run_polling(
        drop_pending_updates=True,
        allowed_updates=Update.ALL_TYPES
    )


if __name__ == "__main__":
    main()
