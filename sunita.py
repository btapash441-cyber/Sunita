#!/usr/bin/env python3
"""
Hotaru - Compliment Bot with ID-based detection + /lines auto-delete
"""

import json
import logging
import random
from pathlib import Path
from telegram import Update, Chat
from telegram.ext import (
    ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
)

# -------------------- CONFIG --------------------
BOT_TOKEN = "8363595054:AAFQuiUyW3HEZUBEKj1bogHg0BMG2EoDWTQ"   # <-- BotFather se token daalo
OWNER_ID = 6475145508                   # <-- Apna Telegram numeric user id daalo (broadcast ke liye)

# Replace with actual IDs
TAPAS_ID = 6475145508   # <-- apna ID daalo
SUNITA_ID = 7908465528  # <-- Sunita ka ID daalo

CHATS_FILE = Path("chats.json")

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
logger = logging.getLogger("hotaru")

# -------------------- LINES --------------------
COMPLIMENTS = [
    "Aap kamaal ke insan ho! 👏",
    "Mazaa aa gaya aapki baat padh ke 😊",
    "Wah! Aapki vibe badi positive hai ✨",
    "Sacchi, aap jaise log group ko zinda dil banate hain 😍",
]

TAPAS_LINES = [
    "Tapas, tumhari muskaan ka jawab nahi 😏",
    "Tapas bhai, tumhara swag sabse alag hai 🔥",
    "Tapas, tumhari baatein ekdum heart-touching hoti hain 💯",
]

SUNITA_LINES = [
    "Sunita, tumhari adaaon ka kya kehna 💖",
    "Sunita, tumhari ek smile se dil garden garden ho jata hai 🌸",
    "Sunita, tum ekdum perfect lagti ho ✨",
]

# -------------------- SAVE CHATS --------------------
def load_chats():
    if CHATS_FILE.exists():
        try:
            return set(json.load(open(CHATS_FILE)))
        except:
            return set()
    return set()

def save_chats(chats):
    json.dump(list(chats), open(CHATS_FILE, "w"))

KNOWN_CHATS = load_chats()

# -------------------- HANDLERS --------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Main Hotaru hoon 😄 Sabko compliments dene aayi hoon!\n"
        "Use: /lines apne liye pyari lines lene ke liye 💕"
    )

async def compliment_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    user = update.effective_user
    msg = update.effective_message

    if chat.type not in (Chat.GROUP, Chat.SUPERGROUP):
        return

    KNOWN_CHATS.add(chat.id)
    save_chats(KNOWN_CHATS)

    if not user:
        return

    if user.id == TAPAS_ID:
        text = random.choice(TAPAS_LINES)
    elif user.id == SUNITA_ID:
        text = random.choice(SUNITA_LINES)
    else:
        text = random.choice(COMPLIMENTS)
        if user.first_name:
            text = f"{user.first_name}, {text}"

    await msg.reply_text(text)

async def lines_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ /lines command to get compliments and auto-delete user message """
    user = update.effective_user
    message = update.effective_message
    if not user:
        return

    # delete user command message
    try:
        await message.delete()
    except:
        pass

    # send compliment
    if user.id == TAPAS_ID:
        text = random.choice(TAPAS_LINES)
    elif user.id == SUNITA_ID:
        text = random.choice(SUNITA_LINES)
    else:
        text = random.choice(COMPLIMENTS)

    await message.reply_text(text)

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user.id != OWNER_ID:
        await update.message.reply_text("Sirf owner broadcast kar sakta hai.")
        return

    text = " ".join(context.args)
    if not text:
        await update.message.reply_text("Use: /broadcast <message>")
        return

    for chat_id in list(KNOWN_CHATS):
        try:
            await context.bot.send_message(chat_id, f"📢 Broadcast:\n\n{text}")
        except:
            pass
    await update.message.reply_text("Broadcast sent ✅")

# -------------------- MAIN --------------------
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("broadcast", broadcast))
    app.add_handler(CommandHandler("lines", lines_command))
    app.add_handler(MessageHandler(filters.TEXT & filters.ChatType.GROUPS, compliment_message))

    app.run_polling()

if __name__ == "__main__":
    main()