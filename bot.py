import asyncio
import os

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from rag import ask

load_dotenv()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Halo! Saya Asisten Pajak. Silakan tanyakan seputar peraturan pajak.\n\n"
        "Catatan: jawaban berdasarkan dokumen yang tersedia dan bukan nasihat pajak resmi."
    )


async def keep_typing(chat):
    """Kirim action 'typing' berulang sampai task ini dibatalkan."""
    try:
        while True:
            await chat.send_action("typing")
            await asyncio.sleep(3)
    except asyncio.CancelledError:
        pass
    except Exception as e:
        print("Typing error:", e)


async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    typing_task = asyncio.create_task(keep_typing(update.message.chat))
    try:
        answer = await asyncio.to_thread(ask, update.message.text)
    except Exception as e:
        print("Error:", e)
        answer = "Maaf, terjadi kesalahan saat memproses pertanyaan. Coba lagi sebentar."
    finally:
        typing_task.cancel()  # hentikan indikator typing, baik sukses maupun error

    # Batas pesan Telegram 4096 karakter
    for i in range(0, len(answer), 4000):
        await update.message.reply_text(answer[i : i + 4000])        


app = ApplicationBuilder().token(os.getenv("TELEGRAM_BOT_TOKEN")).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))

if __name__ == "__main__":
    print("Bot berjalan...")
    app.run_polling()
