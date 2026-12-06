
import logging
import random
import re
import time
import os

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
# CONFIG
# =====================================================

BOT_TOKEN = "9096028943:AAEvrT6hOjQCDO8o2JeHkkOUpoD8t4i08C4"

BOT_NAME = "آریا"

# حالت پاسخ:
# all = پاسخ به تمام پیام‌ها
# mention = فقط منشن و ریپلای
REPLY_MODE = "mention"

# شخصیت ربات
PERSONALITY = "friendly"

# میزان شوخ‌طبعی از 0 تا 100
HUMOR = 65

# میزان صمیمیت از 0 تا 100
FRIENDLINESS = 90

# میزان طول پاسخ از 1 تا 5
RESPONSE_LENGTH = 3

# حداکثر پیام‌های حافظه گروه
GROUP_MEMORY_LIMIT = 80

# حداکثر پیام‌های حافظه هر شخص
USER_MEMORY_LIMIT = 30

# فاصله پاسخ‌ها
COOLDOWN = 2

# احتمال شوخی
JOKE_CHANCE = 35

# فعال بودن حافظه
MEMORY_ENABLED = True

# نمایش اسم کاربران
USE_NAMES = True

# پاسخ به پیام‌های تکراری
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
# RAM MEMORY
# =====================================================

group_memory = defaultdict(
    lambda: deque(maxlen=GROUP_MEMORY_LIMIT)
)

user_memory = defaultdict(
    lambda: deque(maxlen=USER_MEMORY_LIMIT)
)

last_response = {}

user_names = {}

# =====================================================
# RESPONSE DATABASE
# =====================================================

RESPONSES = {

    "سلام": [
        "سلام {name} 😂❤️",
        "سلام به روی ماهت {name}!",
        "عه {name} اومد!",
        "سلام! چه خبر؟",
        "درود بر {name} عزیز!"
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
        "خوبم، چه خبر از تو؟"
    ],

    "خداحافظ": [
        "فعلاً {name}، مراقب خودت باش ❤️",
        "بای بای 😂",
        "منتظرت می‌مونم!",
        "خداحافظ، به سلامت!"
    ],

    "مرسی": [
        "قربونت!",
        "خواهش می‌کنم ❤️",
        "کاری نکردم!",
        "اختیار داری!"
    ],

    "ممنون": [
        "خواهش می‌کنم!",
        "قابلی نداشت ❤️",
        "در خدمتم!",
    ],

    "خنده": [
        "😂😂😂",
        "چیه مگه؟",
        "خنده‌هات واگیر داره!",
        "این همه خنده برای چیه؟"
    ],

    "عشق": [
        "عشق و محبت همیشه خوبه ❤️",
        "چه خبر از عاشقی؟ 😂",
        "عشق که حرف نداره!"
    ],

    "خسته": [
        "یه استراحت کوچیک بد نیست.",
        "امیدوارم زودتر سرحال بشی ❤️",
        "امروز خیلی کار کردی؟"
    ],

    "حوصله": [
        "بیا یه بحث جالب راه بندازیم!",
        "خب بگو ببینم چه موضوعی دوست داری؟",
        "من که همیشه آماده گپم 😂"
    ],

    "ربات": [
        "بله؟ صدام کردی؟ 😂",
        "من اینجام!",
        "آریا در خدمته!"
    ],

    "شب بخیر": [
        "شب تو هم بخیر ❤️",
        "خواب‌های خوب ببینی!",
        "شب خوش {name}!"
    ],

    "صبح بخیر": [
        "صبح تو هم بخیر ❤️",
        "امیدوارم روز خوبی داشته باشی!",
        "صبح بخیر، چه خبر از امروز؟"
    ],

    "کی هستی": [
        "من {bot} هستم، هوش مصنوعی اختصاصی این گروه!",
        "اسمم {bot}ـه، برای گپ زدن اومدم 😂"
    ],

    "چه خبر": [
        "سلامتی! تو چه خبر؟",
        "خبر خاصی نیست، شما بگید 😂",
        "همه چی آرومه، فعلاً!"
    ],

    "دوست": [
        "رفاقت چیز قشنگیه ❤️",
        "دوست خوب نعمته!",
        "چه خبر از رفیقات؟"
    ],

    "ببخشید": [
        "اشکالی نداره!",
        "مهم نیست، راحت باش.",
        "اتفاقه دیگه!"
    ],

    "خوب": [
        "چه عالی!",
        "پس اوضاع روبراهه 😂",
        "خوشحالم که اینطوره!"
    ],

    "بد": [
        "امیدوارم بهتر بشه ❤️",
        "چی شده؟",
        "اگه دوست داری درباره‌ش حرف بزن."
    ],

    "چرا": [
        "سؤال خوبیه! بیشتر توضیح بده.",
        "بستگی به شرایط داره.",
        "منظورت دقیقاً چیه؟"
    ],

}

# =====================================================
# KNOWLEDGE BASE
# =====================================================

KNOWLEDGE = {

    "پایتون": (
        "پایتون یک زبان برنامه‌نویسی سطح بالا و چندمنظوره است. "
        "برای هوش مصنوعی، وب، اتوماسیون و تحلیل داده استفاده می‌شود."
    ),

    "تلگرام": (
        "تلگرام یک پیام‌رسان است که امکان ساخت گروه، کانال، "
        "ربات و ارتباط با API را فراهم می‌کند."
    ),

    "هوش مصنوعی": (
        "هوش مصنوعی شاخه‌ای از علوم کامپیوتر است که "
        "روی ساخت سیستم‌های هوشمند کار می‌کند."
    ),

    "کامپیوتر": (
        "کامپیوتر دستگاهی برای پردازش اطلاعات و اجرای برنامه‌هاست."
    ),

    "اینترنت": (
        "اینترنت شبکه‌ای جهانی برای ارتباط میان دستگاه‌هاست."
    ),

    "ماه": (
        "ماه تنها قمر طبیعی زمین است و نور خورشید را بازتاب می‌دهد."
    ),

    "زمین": (
        "زمین سومین سیاره منظومه شمسی و محل زندگی ماست."
    ),

    "خورشید": (
        "خورشید ستاره مرکز منظومه شمسی است."
    ),

    "پایتخت ایران": "پایتخت ایران تهران است.",

    "پایتخت آلمان": "پایتخت آلمان برلین است.",

    "پایتخت فرانسه": "پایتخت فرانسه پاریس است.",

    "پایتخت ژاپن": "پایتخت ژاپن توکیو است.",

    "پایتخت انگلیس": "پایتخت بریتانیا لندن است.",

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
        "ۀ": "ه",
        "ة": "ه",
        "\u200c": " ",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = re.sub(r"[!؟?.,،؛:]+", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def contains_word(text, word):

    return word in normalize(text)


def get_name(user):

    if not USE_NAMES:
        return "دوست"

    return user.first_name or "دوست"


def remember(chat_id, user_id, name, message):

    if not MEMORY_ENABLED:
        return

    group_memory[chat_id].append({
        "user": name,
        "user_id": user_id,
        "message": message,
        "time": time.time()
    })

    user_memory[(chat_id, user_id)].append(message)

    user_names[(chat_id, user_id)] = name


def get_context(chat_id, user_id):

    if not MEMORY_ENABLED:
        return ""

    messages = list(group_memory[chat_id])

    result = []

    for item in messages[-12:]:

        result.append(
            f"{item['user']}: {item['message']}"
        )

    personal = list(
        user_memory[(chat_id, user_id)]
    )

    return (
        "مکالمات اخیر گروه:\n"
        + "\n".join(result)
        + "\nپیام‌های اخیر خود کاربر:\n"
        + "\n".join(personal[-8:])
    )


# =====================================================
# INTENT DETECTION
# =====================================================

def detect_intent(text):

    text = normalize(text)

    for keyword in RESPONSES:

        if keyword in text:
            return keyword

    return None


def detect_knowledge(text):

    text = normalize(text)

    for keyword, answer in KNOWLEDGE.items():

        if keyword in text:
            return answer

    return None


def detect_math(text):

    text = normalize(text)

    if not re.fullmatch(
        r"[0-9۰-۹٠-٩+\-*/().\s]+",
        text
    ):
        return None

    text = text.translate(
        str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
    )

    text = text.translate(
        str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
    )

    try:

        if len(text) > 100:
            return None

        # فقط عبارت‌های ریاضی مجاز هستند
        import ast
        import operator

        operations = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.USub: operator.neg,
            ast.UAdd: operator.pos,
        }

        def calculate(node):

            if isinstance(node, ast.Expression):
                return calculate(node.body)

            if isinstance(node, ast.Constant):
                if type(node.value) in (int, float):
                    return node.value

            if isinstance(node, ast.UnaryOp):
                op = operations.get(type(node.op))
                if op:
                    return op(calculate(node.operand))

            if isinstance(node, ast.BinOp):
                op = operations.get(type(node.op))
                if op:
                    left = calculate(node.left)
                    right = calculate(node.right)

                    if abs(left) > 10**12 or abs(right) > 10**12:
                        raise ValueError()

                    return op(left, right)

            raise ValueError()

        tree = ast.parse(text, mode="eval")

        answer = calculate(tree)

        if isinstance(answer, float) and answer.is_integer():
            answer = int(answer)

        return f"جواب میشه: {answer} 😎"

    except Exception:
        return None


# =====================================================
# CONVERSATION ENGINE
# =====================================================

def generate_response(
    text,
    user,
    chat_id,
    user_id
):

    name = get_name(user)

    normalized = normalize(text)

    if not normalized:
        return None

    # تشخیص ریاضی
    math_answer = detect_math(text)

    if math_answer:
        return math_answer

    # تشخیص دانش
    knowledge_answer = detect_knowledge(text)

    if knowledge_answer:
        return knowledge_answer

    # تشخیص موضوع
    intent = detect_intent(text)

    if intent:

        answer = random.choice(
            RESPONSES[intent]
        )

        return answer.format(
            name=name,
            bot=BOT_NAME
        )

    # حافظه مکالمه
    history = get_context(chat_id, user_id)

    if contains_word(normalized, "قبلا") or contains_word(
        normalized, "یادت"
    ):

        if history:
            return (
                f"{name}، این چیزها رو از مکالمات اخیر "
                "گروه به خاطر دارم:\n"
                + history[-1200:]
            )

        return "هنوز مکالمه زیادی با هم نداشتیم!"

    # پرسش اسم
    if "اسم من" in normalized:
        return f"اسم پروفایلت {name} هست!"

    # شوخی
    if random.randint(1, 100) <= HUMOR:

        if random.randint(1, 100) <= JOKE_CHANCE:

            jokes = [
                "😂😂 این دیگه از کجا اومد؟",
                "یه لحظه صبر کن دارم فکر می‌کنم!",
                "این گروه بدون شماها چی می‌شد؟ 😂",
                "منم دقیقاً همینو می‌خواستم بگم!",
                "خب خب، جالب شد!",
                "بذار اینو تو حافظه م ثبت کنم 😂",
            ]

            return random.choice(jokes)

    # پاسخ عمومی
    fallback = [

        f"{name}، بیشتر توضیح میدی؟",

        "جالبه! ادامه بده.",

        "نظرت درباره‌ش چیه؟",

        "منظورت رو متوجه شدم، بیشتر بگو.",

        "خب، بعدش چی شد؟",

        "این موضوع جالبیه!",

        "من دارم گوش میدم 😂",

        "میشه یکم بیشتر توضیح بدی؟",

        "به نظرم باید بیشتر درباره‌ش صحبت کنیم.",

        "چه جالب! چرا اینطوری فکر می‌کنی؟",

    ]

    return random.choice(fallback)


# =====================================================
# TELEGRAM COMMANDS
# =====================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        f"""
سلام! من {BOT_NAME} هستم 🤖

هوش مصنوعی اختصاصی گروه شما.

🧠 حافظه موقت
💬 مکالمه فارسی
😂 شوخی و سرگرمی
📚 اطلاعات عمومی
🧮 محاسبات ریاضی

من آماده گفت‌وگو هستم!
"""
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        """
دستورات من:

/start - شروع
/help - راهنما
/memory - نمایش حافظه اخیر
/forgetme - پاک کردن حافظه شخصی
/stats - آمار حافظه
"""
    )


async def memory_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    chat_id = update.effective_chat.id

    messages = list(group_memory[chat_id])

    if not messages:
        await update.message.reply_text(
            "هنوز حافظه‌ای ندارم!"
        )
        return

    result = []

    for item in messages[-10:]:

        result.append(
            f"{item['user']}: {item['message']}"
        )

    await update.message.reply_text(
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

    await update.message.reply_text(
        "حافظه پیام‌های تو از حافظه فعلی گروه پاک شد."
    )


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    chat_id = update.effective_chat.id

    await update.message.reply_text(
        f"""
📊 آمار حافظه

تعداد پیام‌های گروه:
{len(group_memory[chat_id])}

تعداد کاربران شناخته‌شده:
{len([k for k in user_names if k[0] == chat_id])}

حداکثر حافظه گروه:
{GROUP_MEMORY_LIMIT}

حافظه شخصی:
{USER_MEMORY_LIMIT}
"""
    )


# =====================================================
# MESSAGE HANDLER
# =====================================================

def is_mentioned(message, bot_username):

    if not message.entities:
        return False

    for entity in message.entities:

        if entity.type == "mention":

            value = message.text[
                entity.offset:
                entity.offset + entity.length
            ]

            if value.lower() == f"@{bot_username}".lower():
                return True

    return False


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    message = update.effective_message
    user = update.effective_user
    chat = update.effective_chat

    if not message or not message.text:
        return

    if not user or user.is_bot:
        return

    if chat.type not in (
        ChatType.GROUP,
        ChatType.SUPERGROUP
    ):
        return

    text = message.text.strip()

    if not text or text.startswith("/"):
        return

    name = get_name(user)

    # تمام پیام‌ها در حافظه RAM ثبت می‌شوند
    remember(
        chat.id,
        user.id,
        name,
        text
    )

    bot_username = context.bot_data.get(
        "bot_username",
        ""
    )

    mentioned = is_mentioned(
        message,
        bot_username
    )

    replied = (
        message.reply_to_message is not None
        and message.reply_to_message.from_user is not None
        and message.reply_to_message.from_user.id == context.bot.id
    )

    if REPLY_MODE == "mention":

        if not mentioned and not replied:
            return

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
            chat.id,
            user.id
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

        logger.exception("Error processing message")


# =====================================================
# MAIN
# =====================================================

async def post_init(application):

    me = await application.bot.get_me()

    application.bot_data["bot_username"] = me.username

    logger.info(
        "Bot started: @%s",
        me.username
    )


def main():

    if not BOT_TOKEN or BOT_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN":
        raise RuntimeError(
            "توکن تلگرام را در ابتدای main.py وارد کن!"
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
