import asyncio
import sqlite3
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import CommandStart, CommandObject
from aiogram.enums import ParseMode

# BOT TOKENINGIZNI SHU YERGA YOZING
BOT_TOKEN = "8651785365:AAEOMRv0tvoxye-il0W_E5oAdODsSmsJjdo"
BONUS_AMOUNT = 5  # Har bir do'st uchun beriladigan UC miqdori

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# --- MA'LUMOTLAR BAZASINI YARATISH ---
conn = sqlite3.connect('uc_bot.db')
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        balance INTEGER DEFAULT 0,
        referred_by INTEGER
    )
''')
conn.commit()

# --- TUGMALAR (KEYBOARDS) ---
main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="💰 Balans"), KeyboardButton(text="🔗 Do'stlarni taklif qilish")],
        [KeyboardButton(text="💳 UC yechib olish")]
    ],
    resize_keyboard=True
)


# --- HANDLERLAR ---

@dp.message(CommandStart())
async def start_handler(message: Message, command: CommandObject):
    user_id = message.from_user.id
    args = command.args  # Referal ID ni olish

    # Foydalanuvchi bazada bormi tekshiramiz
    cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    user = cursor.fetchone()

    if not user:
        referrer_id = None
        if args and args.isdigit() and int(args) != user_id:
            referrer_id = int(args)
            # Refererga bonus berish
            cursor.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (BONUS_AMOUNT, referrer_id))
            try:
                await bot.send_message(referrer_id,
                                       f"🎉 Tabriklaymiz! Sizning havolangiz orqali do'stingiz kirdi va sizga {BONUS_AMOUNT} UC berildi!")
            except:
                pass  # Agar foydalanuvchi botni bloklagan bo'lsa, xatolik bermaydi

        cursor.execute("INSERT INTO users (user_id, balance, referred_by) VALUES (?, ?, ?)", (user_id, 0, referrer_id))
        conn.commit()

    await message.answer(
        f"Salom, {message.from_user.first_name}! 🎮\nPUBG UC ishlash botiga xush kelibsiz. Tugmalardan foydalaning.",
        reply_markup=main_menu
    )


@dp.message(F.text == "💰 Balans")
async def balance_handler(message: Message):
    user_id = message.from_user.id
    cursor.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,))
    balance = cursor.fetchone()[0]

    await message.answer(f"Sizning hisobingizda: <b>{balance} UC</b> mavjud.", parse_mode=ParseMode.HTML)


@dp.message(F.text == "🔗 Do'stlarni taklif qilish")
async def referral_handler(message: Message):
    user_id = message.from_user.id
    bot_info = await bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start={user_id}"

    text = (
        f"Do'stlaringizni taklif qiling va UC ishlang! 🚀\n\n"
        f"Har bir faol do'stingiz uchun <b>{BONUS_AMOUNT} UC</b> olasiz.\n\n"
        f"Sizning maxsus havolangiz:\n{ref_link}"
    )
    await message.answer(text, parse_mode=ParseMode.HTML)


@dp.message(F.text == "💳 UC yechib olish")
async def withdraw_handler(message: Message):
    user_id = message.from_user.id
    cursor.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,))
    balance = cursor.fetchone()[0]

    MIN_WITHDRAW = 60  # Minimal yechish miqdori

    if balance >= MIN_WITHDRAW:
        await message.answer(
            "UC yechib olish uchun PUBG ID raqamingizni yuboring. (Tez orada adminlar to'lab berishadi)")
        # Bu yerda FSM (State) ishlatib, ID ni qabul qilib, adminga yuborish mantiqini yozishingiz mumkin.
    else:
        await message.answer(f"❌ Hisobingizda yetarli UC yo'q. Minimal yechish miqdori: {MIN_WITHDRAW} UC.")


async def main():
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())