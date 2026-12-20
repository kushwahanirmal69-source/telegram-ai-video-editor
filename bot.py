
import os
import subprocess
import tempfile
from pathlib import Path

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = os.getenv("BOT_TOKEN")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎬 Welcome to AI Video Editor!\n\n"
        "Mujhe apna video bhejo.\n"
        "Main usme auto color aur effects lagaunga."
    )


async def edit_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message

    if msg.video:
        file_id = msg.video.file_id
    elif msg.document:
        file_id = msg.document.file_id
    else:
        return

    await msg.reply_text("⏳ Video editing shuru ho rahi hai...")

    try:
        with tempfile.TemporaryDirectory() as folder:
            input_path = Path(folder) / "input.mp4"
            output_path = Path(folder) / "edited.mp4"

            tg_file = await context.bot.get_file(file_id)
            await tg_file.download_to_drive(custom_path=str(input_path))

            command = [
                "ffmpeg", "-y",
                "-i", str(input_path),
                "-vf",
                "scale=1920:1080:force_original_aspect_ratio=decrease,"
                "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,"
                "eq=contrast=1.06:saturation=1.12:brightness=0.01,"
                "unsharp=5:5:0.5:3:3:0.0",
                "-c:v", "libx264",
                "-preset", "ultrafast",
                "-crf", "23",
                "-c:a", "aac",
                "-b:a", "128k",
                "-movflags", "+faststart",
                str(output_path)
            ]

            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=600
            )

            if result.returncode != 0:
                raise Exception("FFmpeg editing failed")

            await msg.reply_video(
                video=output_path.open("rb"),
                caption="✅ Your edited video is ready!"
            )

    except Exception as e:
        await msg.reply_text(
            "❌ Editing nahi ho payi. Server setup check karna hoga."
        )


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN is missing!")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(
            filters.VIDEO | filters.Document.VIDEO,
            edit_video
        )
    )

    print("Bot started!")
    app.run_polling()


if __name__ == "__main__":
    main()
