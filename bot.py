from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

# === SETTINGS ===
# NOTE: Replace the token and channel username with your actual values if this is going live.
BOT_TOKEN = "8237027988:AAFI8MGv6gvSn5ncW-X0KJRLHp5gZWCiQ-s"
CHANNEL_USERNAME = "@oddsxgod"  # Channel to check membership

# === COMMAND HANDLERS ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles the /start command and initiates the membership check."""
    user_id = update.effective_user.id
    try:
        # Check if the user is a member, admin, or creator of the channel
        member = await context.bot.get_chat_member(CHANNEL_USERNAME, user_id)
        if member.status in ["member", "administrator", "creator"]:
            await send_verified_message(update)
        else:
            await send_join_message(update)
    except Exception:
        # Catch exceptions (e.g., bot not an admin in the channel) and default to asking the user to join
        await send_join_message(update)

async def send_join_message(update: Update):
    """Sends a message prompting the user to join the channel with an inline button."""
    keyboard = [
        [InlineKeyboardButton("🔗 Join Channel", url=f"https://t.me/{CHANNEL_USERNAME.lstrip('@')}")],
        [InlineKeyboardButton("✅ I've Joined", callback_data="check_membership")]
    ]
    await update.message.reply_text(
        "🚨 Please join our channel before using the bot:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def send_verified_message(update: Update):
    """Sends the success message with a link to the main bot."""
    text = (
        "✅ Verified! You’ve joined the channel.\n\n"
        "📥 Now you can download videos safely using our main bot:\n"
        "👉 [@Oddxgod_bot](https://tme/Oddxgod_bot)"
    )
    # Using reply_text here because this is called from the /start command handler
    await update.message.reply_text(text, parse_mode="Markdown")

async def check_membership(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles the callback query when the user taps 'I've Joined'."""
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    try:
        member = await context.bot.get_chat_member(CHANNEL_USERNAME, user_id)
        if member.status in ["member", "administrator", "creator"]:
            # Edit the original message to show success
            await query.edit_message_text(
                "✅ Verified! You’ve joined the channel.\n\n"
                "📥 Now you can download videos safely using our main bot:\n"
                "👉 [@Oddxgod_bot](https://t.me/Oddxgod_bot)",
                parse_mode="Markdown"
            )
        else:
            await query.edit_message_text("❌ You haven’t joined yet. Please join and tap again.")
    except Exception:
        await query.edit_message_text("⚠️ An error occurred during verification. Please ensure the bot is an administrator in the channel and try again.")

# === BUILD THE APP ===
app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(check_membership, pattern="check_membership"))

print("🤖 Bot is running...")
app.run_polling()
