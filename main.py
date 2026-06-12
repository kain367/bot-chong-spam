import telebot
import time
from collections import defaultdict

bot = telebot.TeleBot("8656602016:AAEPqFCaF0eZPjCSfHoIwMCov9d27YSw2Os")

user_history = defaultdict(list)
user_timestamps = defaultdict(list)

SPAM_LIMIT = 5
TIME_WINDOW = 10 

def is_admin(chat_id, user_id):
    try:
        if chat_id == user_id: return False
        admins = bot.get_chat_administrators(chat_id)
        for admin in admins:
            if admin.user.id == user_id: return True
        return False
    except: return False

# --- THÊM PHẦN NÀY ĐỂ XỬ LÝ LỆNH /START ---
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, 
        "🤖 Bot Chống Spam đã sẵn sàng!\n"
        "------------------------------\n"
        "⚠️ QUY ĐỊNH: Không được spam quá 5 tin nhắn trong 10 giây.\n"
        "Nếu vi phạm, ông sẽ bị cấm chat 1 giờ và tin nhắn sẽ bị xóa sạch!\n"
        "Chúc mọi người chat vui vẻ! 🤧"
    )
# ------------------------------------------

@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    now = time.time()
    
    if is_admin(chat_id, user_id):
        return

    user_history[user_id].append(message.message_id)
    user_timestamps[user_id].append(now)
    
    user_timestamps[user_id] = [t for t in user_timestamps[user_id] if now - t < TIME_WINDOW]
    
    if len(user_timestamps[user_id]) > SPAM_LIMIT:
        try:
            bot.restrict_chat_member(
                chat_id, user_id, 
                until_date=int(now + 3600),
                can_send_messages=False
            )
            
            for msg_id in user_history[user_id]:
                try: bot.delete_message(chat_id, msg_id)
                except: pass
            
            bot.send_message(chat_id, f"⚠️ {message.from_user.first_name} bị cấm 1h và đã bị xóa sạch tin nhắn spam! 🤧")
            
            user_history[user_id] = []
            user_timestamps[user_id] = []
        except Exception as e:
            print(f"Lỗi: {e}")

bot.infinity_polling()