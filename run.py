import telebot
from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup
import sqlite3
from datetime import datetime

api = '8294924048:AAGYVIVXSrZbYzoOqImMgcpm7w2dzfju7TE'
bot = telebot.TeleBot(api)

admin_id = 8467127903

username_list = []
order_list = []

order = {
    "50": 79,
    "75": 119,
    "100": 149,
    "150": 219,
    "250": 359,
    "350": 499,
    "500": 729,
    "750": 1179,
    "1000": 1459,
    "1500": 2349,
    "2500": 3629,
    "5000": 7249,
    "10000": 14499
}

def initdb():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        order_amount TEXT,
        order_price INTEGER,
        order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        status TEXT DEFAULT 'pending'
    )''')
    
    conn.commit()
    conn.close()

initdb()

def save_order_to_db(user_id, username, order_amount, order_price):
    """Сохраняет заказ в базу данных"""
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT INTO orders (user_id, username, order_amount, order_price)
        VALUES (?, ?, ?, ?)
        ''', (user_id, username, order_amount, order_price))
        
        conn.commit()
        order_id = cursor.lastrowid
        conn.close()
        
        return order_id
    except Exception as e:
        print(f"Ошибка при сохранении в БД: {e}")
        return None

def get_user_orders(user_id):
    """Получает историю заказов пользователя"""
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        cursor.execute('''
        SELECT order_amount, order_price, order_date, status 
        FROM orders 
        WHERE user_id = ? 
        ORDER BY order_date DESC
        ''', (user_id,))
        
        orders = cursor.fetchall()
        conn.close()
        
        return orders
    except Exception as e:
        print(f"Ошибка при получении заказов: {e}")
        return []

@bot.message_handler(commands=['start'])
def start(message):
    markup = InlineKeyboardMarkup(row_width=2)

    b1 = InlineKeyboardButton("50 звёзд - 79 ₽", callback_data='c1')
    b2 = InlineKeyboardButton("75 звёзд - 119 ₽", callback_data='c2')
    b3 = InlineKeyboardButton("100 звёзд - 149 ₽", callback_data='c3')
    b4 = InlineKeyboardButton("150 звёзд - 219 ₽", callback_data='c4')
    b5 = InlineKeyboardButton("250 звёзд - 359 ₽", callback_data='c5')
    b6 = InlineKeyboardButton("350 звёзд - 499 ₽", callback_data='c6')
    b7 = InlineKeyboardButton("500 звёзд - 729 ₽", callback_data='c7')
    b8 = InlineKeyboardButton("750 звёзд - 1179 ₽", callback_data='c8')
    b9 = InlineKeyboardButton("1000 звёзд - 1459 ₽", callback_data='c9')
    b10 = InlineKeyboardButton("1500 звёзд - 2349 ₽", callback_data='c10')
    b11 = InlineKeyboardButton("2500 звёзд - 3629 ₽", callback_data='c11')
    b12 = InlineKeyboardButton("5000 звёзд - 7249 ₽", callback_data='c12')
    b13 = InlineKeyboardButton("10000 звёзд - 14499 ₽", callback_data='c13')

    markup.add(b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13)

    bot.send_message(message.chat.id, "Привет, ты в магазине Zvezdi Shop. Тут можешь купить звёзды по самой дешёвой цене рынка", parse_mode='HTML', reply_markup=markup)

@bot.message_handler(commands=['myorders'])
def my_orders(message):
    """Показывает историю заказов пользователя"""
    orders = get_user_orders(message.from_user.id)
    
    if not orders:
        bot.send_message(message.chat.id, "У вас пока нет заказов.")
        return
    
    orders_text = "📋 Ваши заказы:\n\n"
    for order_item in orders:
        order_amount, order_price, order_date, status = order_item
        status_emoji = "✅" if status == "completed" else "⏳" if status == "pending" else "❌"
        orders_text += f"{status_emoji} {order_amount} звёзд - {order_price} ₽\n"
        orders_text += f"📅 {order_date}\n\n"
    
    bot.send_message(message.chat.id, orders_text)

@bot.message_handler()
def send_data(message):
    markup = InlineKeyboardMarkup()
    back = InlineKeyboardButton("Вернуться назад", callback_data="back")
    markup.add(back)

    uname = message.text
    username_list.append(uname)

    if username_list and order_list:
        last_username = username_list[-1]
        last_order = order_list[-1]
        order_price = order[last_order]
        
        # Сохраняем заказ в базу данных
        order_id = save_order_to_db(
            user_id=message.from_user.id,
            username=last_username,
            order_amount=last_order,
            order_price=order_price
        )
        
        if order_id:
            # Отправляем уведомление админу
            bot.send_message(
                admin_id, 
                f"🆕 Поступил заказ #{order_id}:\n"
                f"👤 Пользователь: {last_username}\n"
                f"⭐ Количество звёзд: {last_order}\n"
                f"💰 Сумма: {order_price} ₽\n"
                f"🆔 ID пользователя: {message.from_user.id}"
            )
            
            # Отправляем сообщение пользователю
            bot.send_message(
                message.chat.id, 
                f"✅ Заказ оформлен!\n\n"
                f"К оплате: <b>{order_price}</b> руб.\n"
                f"Номер карты для оплаты: <code>2200702042615984</code>\n\n"
                f"После оплаты отправьте скриншот чека администратору @syncIF",
                parse_mode='HTML', 
                reply_markup=markup
            )
        else:
            bot.send_message(
                message.chat.id,
                "❌ Произошла ошибка при оформлении заказа. Попробуйте еще раз.",
                reply_markup=markup
            )

@bot.callback_query_handler(func=lambda call: True)
def handle_button_click(call):
    if call.data == "back":
        markup = InlineKeyboardMarkup(row_width=2)

        b1 = InlineKeyboardButton("50 звёзд - 79 ₽", callback_data='c1')
        b2 = InlineKeyboardButton("75 звёзд - 119 ₽", callback_data='c2')
        b3 = InlineKeyboardButton("100 звёзд - 149 ₽", callback_data='c3')
        b4 = InlineKeyboardButton("150 звёзд - 219 ₽", callback_data='c4')
        b5 = InlineKeyboardButton("250 звёзд - 359 ₽", callback_data='c5')
        b6 = InlineKeyboardButton("350 звёзд - 499 ₽", callback_data='c6')
        b7 = InlineKeyboardButton("500 звёзд - 729 ₽", callback_data='c7')
        b8 = InlineKeyboardButton("750 звёзд - 1179 ₽", callback_data='c8')
        b9 = InlineKeyboardButton("1000 звёзд - 1459 ₽", callback_data='c9')
        b10 = InlineKeyboardButton("1500 звёзд - 2349 ₽", callback_data='c10')
        b11 = InlineKeyboardButton("2500 звёзд - 3629 ₽", callback_data='c11')
        b12 = InlineKeyboardButton("5000 звёзд - 7249 ₽", callback_data='c12')
        b13 = InlineKeyboardButton("10000 звёзд - 14499 ₽", callback_data='c13')

        markup.add(b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13)

        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="Привет, ты в магазине Zvezdi Shop. Тут можешь купить звёзды по самой дешёвой цене рынка",
            parse_mode='HTML',
            reply_markup=markup
        )
    
    else:
        markup = InlineKeyboardMarkup()
        back = InlineKeyboardButton("Вернуться назад", callback_data="back")
        markup.add(back)
        
        order_mapping = {
            "c1": "50", "c2": "75", "c3": "100", "c4": "150", "c5": "250",
            "c6": "350", "c7": "500", "c8": "750", "c9": "1000", "c10": "1500",
            "c11": "2500", "c12": "5000", "c13": "10000"
        }
        
        if call.data in order_mapping:
            order_amount = order_mapping[call.data]
            order_list.append(order_amount)
            
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text="Пожалуйста, напишите свой юзернейм аккаунта, на который необходимо зачислить звёзды (формат: @ivan13)",
                parse_mode='HTML',
                reply_markup=markup
            )
            bot.register_next_step_handler(call.message, send_data)

bot.infinity_polling()