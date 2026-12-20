import os
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = os.environ["BOT_TOKEN"]
TMDB_KEY = os.environ["TMDB_API_KEY"]

TMDB = "https://api.themoviedb.org/3"
POSTER = "https://image.tmdb.org/t/p/w500"

async def send_movies(update: Update, movies):
    if not movies:
        await update.message.reply_text("No movie found. Check spelling and try again.")
        return
    for m in movies[:3]:
        year = (m.get("release_date") or "")[:4]
        text = (
            f"{m.get('title', 'Unknown')} ({year})\n"
            f"Rating: {m.get('vote_average', 0)}/10\n"
            f"{(m.get('overview') or '')[:500]}"
        )
        poster = m.get("poster_path")
        if poster:
            await update.message.reply_photo(POSTER + poster, caption=text[:1024])
        else:
            await update.message.reply_text(text)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to Moviedhamaka! 🎬\n"
        "Send any movie name, example: Interstellar\n"
        "Or send /trending for today's trending movies."
    )

async def trending(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        r = requests.get(f"{TMDB}/trending/movie/day",
                         params={"api_key": TMDB_KEY}, timeout=15)
        r.raise_for_status()
        await send_movies(update, r.json().get("results", []))
    except Exception:
        await update.message.reply_text("Sorry, trending is not loading right now. Try again.")

async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.message.text.strip()
    if not q:
        return
    try:
        r = requests.get(f"{TMDB}/search/movie",
                         params={"api_key": TMDB_KEY, "query": q}, timeout=15)
        r.raise_for_status()
        await send_movies(update, r.json().get("results", []))
    except Exception:
        await update.message.reply_text("Sorry, search failed. Try again in a minute.")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("trending", trending))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, search))
    port = int(os.environ.get("PORT", "10000"))
    url = os.environ.get("RENDER_EXTERNAL_URL")
    if url:
        app.run_webhook(listen="0.0.0.0", port=port, url_path=BOT_TOKEN, webhook_url=f"{url}/{BOT_TOKEN}")
    else:
        app.run_polling()

if __name__ == "__main__":
    main()
