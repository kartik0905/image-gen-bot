from dotenv import load_dotenv
load_dotenv() 
import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_API_KEY)

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a welcome message when the /start command is issued."""
    user = update.effective_user
    await update.message.reply_html(
        f"Hi {user.mention_html()}! 👋\n\nJust send me a text prompt, and I'll generate an image for you using DALL-E 3. \n\nFor example: 'A cute robot drinking coffee'",
    )

async def generate_image(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Generates an image based on the user's text prompt."""
    prompt = update.message.text
    if not prompt:
        await update.message.reply_text("Please provide a prompt after the command.")
        return


    await update.message.reply_text("🎨 Generating your image, please wait...")

    try:

        response = client.images.generate(
            model="dall-e-3",  
            prompt=prompt,
            n=1,  
            size="1024x1024"  
        )
        

        image_url = response.data[0].url
        

        await update.message.reply_photo(photo=image_url, caption=f"Here is your image for: '{prompt}'")

    except Exception as e:
        logger.error(f"Error generating image: {e}")
        await update.message.reply_text("Sorry, I couldn't generate an image. The prompt might be too complex or violate safety policies. Please try another one.")

def main() -> None:
    """Start the bot."""

    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()


    application.add_handler(CommandHandler("start", start))


    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, generate_image))


    print("Bot is running...")
    application.run_polling()

if __name__ == '__main__':
    main()