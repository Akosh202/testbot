from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = "8374594889:AAEUfBNjOZxBY7TwqgvnO917E6pMIYIgIg8"

# Foydalanuvchilar va testlar ma'lumotlari
users = {}        # user_id: {"name": str, "state": str}
tests = {}        # code: answer
answered = {}     # code: set(user_id)

# Klaviatura
keyboard = ReplyKeyboardMarkup(
    [["🆕 Yangi test yaratish"], ["📝 Testga javob berish"]],
    resize_keyboard=True
)

# /start buyrug‘i
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    users[user_id] = {"state": "name"}
    await update.message.reply_text(
        "📝 Ism va familiyangizni kiriting.\n"
        "Lotin harflaridan foydalaning."
    )

# Matn xabarlarini qabul qiluvchi handler
async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    text = update.message.text.strip()

    if user_id not in users:
        await update.message.reply_text("❗ Iltimos /start buyrug‘ini bosing.")
        return

    state = users[user_id]["state"]

    # 1️⃣ Ism kiritish
    if state == "name":
        users[user_id]["name"] = text
        users[user_id]["state"] = "menu"
        await update.message.reply_text(
            "✅ Ma'lumot saqlandi.\n\nBo‘limni tanlang 👇",
            reply_markup=keyboard
        )
        return

    # 2️⃣ Tugmalar
    if text == "🆕 Yangi test yaratish":
        await update.message.reply_text(
            "Test nomi + javob kalitini kiriting\n\n"
            "Misol:\nMatematika+abcdabcd"
        )
        return

    if text == "📝 Testga javob berish":
        await update.message.reply_text(
            "Test kodi * javob\n\n"
            "Misol:\n101*abcdabcd"
        )
        return

    # 3️⃣ Test yaratish
    if "+" in text:
        try:
            name, answer = text.split("+", 1)
            code = str(len(tests) + 100)
            tests[code] = answer.lower()
            answered[code] = set()
            await update.message.reply_text(
                f"✅ Test yaratildi!\n🆔 Kod: {code}"
            )
        except Exception as e:
            await update.message.reply_text(f"❌ Test yaratishda xatolik: {e}")
        return

    # 4️⃣ Testga javob
    if "*" in text:
        try:
            code, user_answer = text.split("*", 1)
            user_answer = user_answer.lower()

            if code not in tests:
                await update.message.reply_text("❌ Test topilmadi.")
                return

            if user_id in answered[code]:
                await update.message.reply_text("⚠️ Siz bu testga javob bergansiz.")
                return

            answered[code].add(user_id)

            if user_answer == tests[code]:
                await update.message.reply_text("🎉 To‘g‘ri!")
            else:
                await update.message.reply_text(f"❌ Noto‘g‘ri.\nTo‘g‘ri javob: {tests[code]}")
        except Exception as e:
            await update.message.reply_text(f"❌ Xatolik: {e}")
        return

    await update.message.reply_text("❗ Buyruq noto‘g‘ri.")

# Asosiy funksiyani ishga tushirish
def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
    print("🤖 Bot ishga tushdi")
    app.run_polling()

if __name__ == "__main__":
    main()



