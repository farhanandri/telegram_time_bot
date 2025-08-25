import os
import logging
import pytz
from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Token dari environment variable
BOT_TOKEN = os.environ.get('BOT_TOKEN')

# Keyboard layout
keyboard_layout = [
    ['/start', '/help', '/now'],
    ['/convert 15:30', '/convert 09:00']
]

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk perintah /start"""
    user = update.effective_user
    welcome_text = f"""
👋 Halo {user.first_name}! 

🤖 Saya adalah **Time Converter Bot** 
🔄 Mengonversi WIB (UTC+7) ke UTC (GMT+0)

**✨ Perintah yang tersedia:**
/start - Memulai bot
/help - Bantuan penggunaan
/now - Waktu saat ini (WIB & UTC)
/convert [waktu] - Konversi waktu

**📋 Contoh penggunaan:**
/convert 15:30
/convert 2023-12-25 15:30
/convert 08:45:30

⏰ WIB = UTC+7 (Waktu Indonesia Barat)
"""
    reply_markup = ReplyKeyboardMarkup(keyboard_layout, resize_keyboard=True)
    await update.message.reply_text(welcome_text, parse_mode='Markdown', reply_markup=reply_markup)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk perintah /help"""
    help_text = """
**📖 Panduan Penggunaan Bot**

**1. 🕐 Waktu Saat Ini**
   /now - Lihat waktu saat ini dalam WIB dan UTC

**2. 🔄 Konversi Waktu**
   /convert 15:30
   /convert 2023-12-25 15:30:00

**3. 📅 Format Waktu yang Didukung:**
   • HH:MM (15:30)
   • HH:MM:SS (15:30:45)
   • YYYY-MM-DD HH:MM (2023-12-25 15:30)
   • YYYY-MM-DD HH:MM:SS (2023-12-25 15:30:45)

**4. ℹ️ Informasi:**
   • WIB (Waktu Indonesia Barat) = UTC+7
   • UTC = Waktu Universal Terkoordinasi (GMT+0)
   • Selisih waktu: 7 jam

**🔧 Contoh lengkap:**
/convert 14:30
/convert 2024-01-15 09:00:00
"""
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def now_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk perintah /now"""
    try:
        # Waktu saat ini dalam UTC
        now_utc = datetime.now(pytz.utc)
        
        # Konversi ke WIB (UTC+7)
        wib_time = now_utc.astimezone(pytz.timezone('Asia/Jakarta'))
        
        response = f"""
**🕐 Waktu Saat Ini:**

📍 **WIB (UTC+7):** 
`{wib_time.strftime('%Y-%m-%d %H:%M:%S')}`

🌍 **UTC (GMT+0):** 
`{now_utc.strftime('%Y-%m-%d %H:%M:%S')}`

⏰ **Selisih:** 7 jam
"""
        await update.message.reply_text(response, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Error in now_command: {e}")
        await update.message.reply_text("❌ Terjadi error saat mengambil waktu saat ini.")

async def convert_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk perintah /convert"""
    if not context.args:
        await update.message.reply_text(
            "❌ Mohon berikan waktu yang ingin dikonversi.\n\n"
            "**Contoh:**\n"
            "/convert 15:30\n"
            "/convert 2023-12-25 15:30\n"
            "/convert 08:45:30", 
            parse_mode='Markdown'
        )
        return
    
    time_input = " ".join(context.args)
    
    try:
        # Format waktu yang didukung
        time_formats = [
            '%H:%M',           # 15:30
            '%H:%M:%S',        # 15:30:45
            '%Y-%m-%d %H:%M',      # 2023-12-25 15:30
            '%Y-%m-%d %H:%M:%S'   # 2023-12-25 15:30:45
        ]
        
        parsed_time = None
        for fmt in time_formats:
            try:
                parsed_time = datetime.strptime(time_input, fmt)
                break
            except ValueError:
                continue
        
        if parsed_time is None:
            raise ValueError("Format waktu tidak dikenali")
        
        # PERBAIKAN: Handle tanggal default (tahun 1900)
        if parsed_time.year == 1900:
            # Gunakan tanggal hari ini untuk input waktu saja
            today = datetime.now().date()
            parsed_time = datetime.combine(today, parsed_time.time())
        
        # Asumsikan waktu input adalah WIB (UTC+7)
        wib_tz = pytz.timezone('Asia/Jakarta')
        wib_time = wib_tz.localize(parsed_time)
        
        # Konversi ke UTC
        utc_time = wib_time.astimezone(pytz.utc)
        
        # PERBAIKAN: Format output sesuai input user
        if len(time_input) <= 8:  # Hanya waktu (HH:MM atau HH:MM:SS)
            wib_str = wib_time.strftime('%H:%M:%S')
            utc_str = utc_time.strftime('%H:%M:%S')
            date_info = f"📅 **Tanggal:** {wib_time.strftime('%Y-%m-%d')} (hari ini)"
        else:  # Include tanggal
            wib_str = wib_time.strftime('%Y-%m-%d %H:%M:%S')
            utc_str = utc_time.strftime('%Y-%m-%d %H:%M:%S')
            date_info = f"📅 **Hari:** {wib_time.strftime('%A')}"
        
        response = f"""
**✅ Hasil Konversi:**

📍 **WIB (UTC+7):** 
`{wib_str}`

🌍 **UTC (GMT+0):** 
`{utc_str}`

⏰ **Selisih:** 7 jam
{date_info}
"""
        await update.message.reply_text(response, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Error in convert_command: {e}")
        error_response = f"""
❌ **Error:** {str(e)}

**📋 Format yang didukung:**
• 15:30
• 15:30:45
• 2023-12-25 15:30
• 2023-12-25 15:30:45

**🔧 Contoh:**
/convert 15:30
/convert 2024-01-15 09:00:00
"""
        await update.message.reply_text(error_response, parse_mode='Markdown')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk pesan biasa"""
    text = update.message.text.lower()
    
    if any(word in text for word in ['wib', 'utc', 'jam', 'time', 'konversi', 'convert']):
        response = """
🤖 Butuh bantuan konversi waktu WIB ke UTC?

**✨ Gunakan perintah:**
/now - Waktu saat ini
/convert [waktu] - Konversi waktu
/help - Bantuan lengkap

**⚡ Contoh cepat:**
/convert 15:30
/convert 09:00
"""
        await update.message.reply_text(response, parse_mode='Markdown')
    else:
        await update.message.reply_text(
            "Halo! 👋 Saya bot konverter waktu WIB ke UTC.\n\n"
            "Gunakan /help untuk melihat panduan lengkap.",
            parse_mode='Markdown'
        )

def main():
    """Main function"""
    # Validasi token
    if not BOT_TOKEN:
        logger.error("❌ BOT_TOKEN belum diatur! Silakan set environment variable BOT_TOKEN")
        return
    
    # Buat application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Tambahkan handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("now", now_command))
    application.add_handler(CommandHandler("convert", convert_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Start bot
    logger.info("🤖 Bot sedang berjalan di Railway...")
    print("====================================")
    print("🤖 Telegram Time Bot Started!")
    print("📍 Converting WIB (UTC+7) to UTC")
    print("🚀 Hosted on Railway")
    print("====================================")
    
    application.run_polling()

if __name__ == "__main__":
    main()