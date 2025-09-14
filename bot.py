import logging
import aiohttp
import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

# === НАСТРОЙКИ ===
TELEGRAM_TOKEN = "8343556258:AAEgFWuPAXEaGb2XqmMTDBgTZCNFNEdnHRM"
DEEPSEEK_API_KEY = "sk-cedf1ae1cd8b4863a74cd88199eec9db"
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"

# === ЛОГИ ===
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# === ФУНКЦИИ ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! Задай мне вопрос, и я спрошу DeepSeek 🤖")

async def split_message(text, max_length=4096):
    return [text[i:i+max_length] for i in range(0, len(text), max_length)]

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text

    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": user_text}],
        "temperature": 0.7  # опционально: контроль креативности
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(DEEPSEEK_API_URL, headers=headers, json=data, timeout=30) as response:
                response.raise_for_status()
                result = await response.json()
                answer = result["choices"][0]["message"]["content"]
                
                # Разделение длинных сообщений
                if len(answer) > 4096:
                    chunks = await split_message(answer)
                    for chunk in chunks:
                        await update.message.reply_text(chunk)
                else:
                    await update.message.reply_text(answer)
                    
    except asyncio.TimeoutError:
        await update.message.reply_text("⏰ Превышено время ожидания ответа")
    except aiohttp.ClientError as e:
        logger.error(f"Ошибка сети: {e}")
        await update.message.reply_text("🌐 Ошибка соединения с API")
    except KeyError:
        logger.error("Неверный формат ответа от API")
        await update.message.reply_text("❌ Ошибка в формате ответа")
    except Exception as e:
        logger.error(f"Неизвестная ошибка: {e}")
        await update.message.reply_text("😢 Произошла неизвестная ошибка")

# === ЗАПУСК БОТА ===
def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Бот запущен...")
    app.run_polling()

if __name__ == "__main__":
    main()
