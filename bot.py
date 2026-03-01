# bot.py
import os
import logging
import random
import string
from flask import Flask, request
from telegram import Bot, Update
from telegram.ext import Dispatcher, CommandHandler, MessageHandler, filters

# লগিং সেটআপ
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# কনফিগারেশন
BOT_TOKEN = os.environ.get('7959113034:AAHbOsjzkJgDXwn4r86uTVLoAySEoDRptCk')  # Railway/Render এ Environment Variable থেকে নিবে
if not BOT_TOKEN:
    raise ValueError("No BOT_TOKEN found. Please set BOT_TOKEN environment variable.")

# আপনার বটের ডিফল্ট লিংক (এটি ইউজার পাবে)
DEFAULT_LINK = "https://t.me/your_channel_link"  # আপনার চ্যানেল/গ্রুপের লিংক দিন

# Flask অ্যাপ তৈরি (ওয়েবহুকের জন্য)
app = Flask(__name__)

# বট এবং ডিসপ্যাচার ইনিশিয়ালাইজ
bot = Bot(token=BOT_TOKEN)
dispatcher = Dispatcher(bot, None, use_context=True)

# ইউনিক লিংক জেনারেট করার ফাংশন
def generate_unique_link():
    """একটি ইউনিক আইডি সহ লিংক জেনারেট করে"""
    random_id = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
    return f"https://t.me/{(bot.username)}?start={random_id}"

# স্টার্ট কমান্ড হ্যান্ডলার
def start(update, context):
    """/start কমান্ড দিলে ইউজারকে লিংক পাঠায়"""
    user = update.effective_user
    args = context.args
    
    if args:
        # যদি ইউজার ইউনিক লিংক দিয়ে আসে (যেমন: /start abcd123)
        link_id = args[0]
        logger.info(f"User {user.id} clicked link with ID: {link_id}")
        
        # এখানে আপনি চাইলে link_id ডাটাবেজে সেভ করতে পারেন
        # এখন ইউজারকে ডিফল্ট লিংকে পাঠান
        update.message.reply_text(
            f"👋 হ্যালো {user.first_name}!\n\n"
            f"আপনি ইউনিক লিংক {link_id} ব্যবহার করেছেন।\n"
            f"এখন আপনি আপনার গন্তব্যে যেতে পারেন:\n"
            f"{DEFAULT_LINK}"
        )
    else:
        # সাধারণ /start কমান্ড
        # ইউজারের জন্য ইউনিক লিংক জেনারেট করুন
        unique_link = generate_unique_link()
        
        update.message.reply_text(
            f"👋 হ্যালো {user.first_name}!\n\n"
            f"আপনার জন্য একটি স্পেশাল লিংক তৈরি করা হয়েছে:\n"
            f"{unique_link}\n\n"
            f"এই লিংকটি আপনার বন্ধুদের সাথে শেয়ার করুন!"
        )
        
        logger.info(f"Generated unique link for user {user.id}: {unique_link}")

# হেল্প কমান্ড
def help_command(update, context):
    """হেল্প কমান্ড হ্যান্ডলার"""
    help_text = """
🤖 **বট ব্যবহারের নিয়মাবলী:**

/start - বট স্টার্ট করুন এবং আপনার ইউনিক লিংক নিন
/help - এই হেল্প মেসেজ দেখুন
/link - আপনার বর্তমান লিংক দেখুন

**এই বট কিভাবে কাজ করে:**
1. /start দিলে আপনি একটি ইউনিক লিংক পাবেন
2. সেই লিংক শেয়ার করলে কে ক্লিক করেছে তা ট্র্যাক করা যায়
3. কেউ লিংকে ক্লিক করলে সে নির্দিষ্ট গন্তব্যে পৌঁছে যাবে

❤️ ধন্যবাদ ব্যবহারের জন্য!
    """
    update.message.reply_text(help_text, parse_mode='Markdown')

# লিংক কমান্ড
def link_command(update, context):
    """ইউজারকে তার লিংক দেখায়"""
    user = update.effective_user
    unique_link = generate_unique_link()  # নতুন করে জেনারেট করছে
    
    update.message.reply_text(
        f"🔗 আপনার বর্তমান লিংক:\n{unique_link}\n\n"
        f"এই লিংকটি ব্যবহার করুন এবং ক্লিক ট্র্যাক করুন!"
    )

# আননোন কমান্ড হ্যান্ডলার
def unknown(update, context):
    """অজানা কমান্ড হ্যান্ডলার"""
    update.message.reply_text("❌ দুঃখিত, আমি এই কমান্ড বুঝতে পারিনি। /help দেখুন।")

# ওয়েবহুক সেটআপ
@app.route(f'/{BOT_TOKEN}', methods=['POST'])
def webhook():
    """টেলিগ্রাম থেকে ওয়েবহুক রিকোয়েস্ট হ্যান্ডল করে"""
    update = Update.de_json(request.get_json(force=True), bot)
    dispatcher.process_update(update)
    return 'OK', 200

@app.route('/')
def index():
    """রুট URL চেক করার জন্য"""
    return '🤖 বট চলছে!', 200

# হ্যান্ডলার রেজিস্টার করা
dispatcher.add_handler(CommandHandler("start", start))
dispatcher.add_handler(CommandHandler("help", help_command))
dispatcher.add_handler(CommandHandler("link", link_command))
dispatcher.add_handler(MessageHandler(filters.COMMAND, unknown))

if __name__ == '__main__':
    # লোকাল টেস্টিং এর জন্য
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'polling':
        # পোলিং মোডে রান (লোকাল টেস্টিং এর জন্য)
        from telegram.ext import Updater
        updater = Updater(token=BOT_TOKEN, use_context=True)
        updater.dispatcher.add_handler(CommandHandler("start", start))
        updater.dispatcher.add_handler(CommandHandler("help", help_command))
        updater.dispatcher.add_handler(CommandHandler("link", link_command))
        updater.dispatcher.add_handler(MessageHandler(filters.COMMAND, unknown))
        
        updater.start_polling()
        logger.info("বট পোলিং মোডে চালু হয়েছে...")
        updater.idle()
    else:
        # ওয়েবহুক মোডে রান (প্রোডাকশন এর জন্য)
        port = int(os.environ.get('PORT', 8080))
        app.run(host='0.0.0.0', port=port)