import asyncio
import shlex
from asyncio import sleep
from shlex import split

from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, filters, MessageHandler
import subprocess
import re
import logging

from commands import *
from variables import *

main_keyboard = [
    ["/help", "/fastfetch"],
    ["/sleep 8h", "/sleep 30m"],
    ["/reboot", "/shutdown"]
]
main_keyboard_markup = ReplyKeyboardMarkup(main_keyboard, resize_keyboard=True)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Allowed_ids = set(ALLOWED_IDS) if isinstance(ALLOWED_IDS, (list, tuple, set)) else {ALLOWED_IDS}

async def run_command(update: Update, cmd: str) -> str:
    try:
        proc = await asyncio.create_subprocess_exec(
            *shlex.split(cmd),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE)

        stdout, stderr = await proc.communicate()
        if proc.returncode:
            await update.message.reply_text(f"Error while executing, {cmd} returned {proc.returncode}:\n"
                                                   f"{stderr}")
            return proc.returncode

        return stdout.decode()
    except Exception as e:
        await update.message.reply_text(f"Exceltion while executing {cmd}: \n"
                                        f"{e}")

async def print_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("📌 Available commands:\n"
                                    "- /help — Show this message\n"
                                    "- /reboot — Reboot the system\n"
                                    "- /shutdown — Shutdown the system\n"
                                    "- /fastfetch — Show system information"
                                    )

async def sleep_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ Use /sleep with argument (example: /sleep 8h or /sleep 30m)")

    regular = re.match(r"(\d+)([mhs])", context.args[0])
    if not regular:
        return await update.message.reply_text("⚠️ Invalid argument. Use format like 30m, 8h or 45s")

    seconds, unit = regular.groups()
    seconds = int(seconds)
    if unit == "m":
        seconds *= 60
    elif unit == "h":
        seconds *= 3600

    await update.message.reply_text(f"Going to sleep for {context.args[0]} 👋")
    #subprocess.run(list(SleepCommand.split()) + [str(seconds)])
    await run_command(update, SleepCommand + str(seconds))
    await sleep(10)
    await update.message.reply_text("I'm back 😎")

async def reboot_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("I’ll be back 😎")
    #subprocess.run(list(RebootCommand.split()))
    await run_command(update, RebootCommand)

async def shutdown_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Bye bye 👋")
    await run_command(update, ShutdownCommand)

async def fastfetch_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    #await update.message.reply_text(subprocess.run(list(FastfetchCommand.split()), capture_output=True, text=True).stdout.strip())
    stdout = await run_command(update, FastfetchCommand)
    await update.message.reply_text(stdout)

def start():
    application = Application.builder().token(TOKEN).build()

    user_filter = filters.User(user_id=list(Allowed_ids))

    application.add_handler(CommandHandler("help", print_help))
    application.add_handler(CommandHandler("sleep", sleep_command, filters=user_filter))
    application.add_handler(CommandHandler("reboot", reboot_command, filters=user_filter))
    application.add_handler(CommandHandler("shutdown", shutdown_command, filters=user_filter))
    application.add_handler(CommandHandler("fastfetch", fastfetch_command, filters=user_filter))

    application.add_handler(MessageHandler(filters.TEXT & user_filter, print_help))

    async def notify_startup(application):
        await application.bot.send_message(chat_id=CHAT_ID, text="Heyooo, I`m waking up! 👋", reply_markup=main_keyboard_markup)

    application.post_init = notify_startup
    application.run_polling(allowed_updates=Update.ALL_TYPES)
    logger.info("Bot started")

if __name__ == "__main__":
    start()