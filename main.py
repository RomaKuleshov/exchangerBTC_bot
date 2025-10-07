import telebot
import cherrypy
import time
from telebot import types

token = 'YOUR_BOT_TOKEN'  # Замените на токен от @BotFather
bot = telebot.TeleBot(token)

WEBHOOK_HOST = 'YOUR_SERVER_IP'  # Замените на IP вашего сервера
WEBHOOK_PORT = 443
WEBHOOK_LISTEN = '0.0.0.0'
WEBHOOK_SSL_CERT = 'server.crt'
WEBHOOK_SSL_PRIV = 'server.key'

WEBHOOK_URL_BASE = f"https://{WEBHOOK_HOST}:{WEBHOOK_PORT}"
WEBHOOK_URL_PATH = f"/{token}/"

# Заглушка для данных кошелька и курса
btc_address = 'mock_btc_address_123456789'
qiwi_address = '+79991234567'
mock_btc_rate = 5000000  # Заглушка: 1 BTC = 5,000,000 RUB
user_balances = {}  # Простая заглушка для хранения балансов пользователей


# Проверка, является ли ввод числом
def isfloat(value):
    try:
        float(value)
        return True
    except ValueError:
        return False


# Webhook сервер для обработки запросов Telegram
class WebhookServer(object):
    @cherrypy.expose
    def index(self):
        if 'content-length' in cherrypy.request.headers and \
                'content-type' in cherrypy.request.headers and \
                cherrypy.request.headers['content-type'] == 'application/json':
            length = int(cherrypy.request.headers['content-length'])
            json_string = cherrypy.request.body.read(length).decode("utf-8")
            update = telebot.types.Update.de_json(json_string)
            bot.process_new_updates([update])
            return ''
        else:
            raise cherrypy.HTTPError(403)


# Обработчик команды /start
@bot.message_handler(commands=["start"])
def start(message):
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    keyboard.add(*[types.KeyboardButton(name) for name in ['💼 Кошелек', '📊 Обмен BTC', '🚀 О сервисе']])
    bot.send_message(message.chat.id, f'✌️ Привет, {message.chat.first_name}!\n\n'
                                      '🏧 <b>CryptoLearn</b> - учебный обменник для Bitcoin.\n'
                                      'Тренируйся обменивать BTC на RUB и обратно!\n',
                     reply_markup=keyboard, parse_mode="Html")


# Обработчик ввода суммы для обмена
def process_amount(message, operation='buy'):
    chat_id = message.chat.id
    if message.text.isdigit() or isfloat(message.text):
        amount = float(message.text)
        if amount < 500:
            sent = bot.send_message(chat_id, '❌ Сумма в рублях <b>не должна быть меньше</b> 500 рублей',
                                    parse_mode="Html")
            bot.register_next_step_handler(sent, process_amount, operation)
        elif amount > 20000:
            sent = bot.send_message(chat_id, '❌ Сумма в рублях <b>не должна быть больше</b> 20000 рублей',
                                    parse_mode="Html")
            bot.register_next_step_handler(sent, process_amount, operation)
        else:
            if operation == 'buy':
                btc_amount = amount / mock_btc_rate
                btc_amount = round(btc_amount, 6)
                bot.send_message(chat_id, f'✅ {amount} RUB = {btc_amount} BTC\n\n'
                                          f'Для покупки {btc_amount} BTC переведите {amount} RUB на QIWI:\n'
                                          f'<b>{qiwi_address}</b>\n'
                                          f'<b>Комментарий:</b> mock_{chat_id}_{int(time.time())}', parse_mode="Html")
                keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
                keyboard.add(*[types.KeyboardButton(name) for name in ['✅ Подтвердить', '❌ Отказаться']])
                bot.send_message(chat_id, 'Выберите действие:', reply_markup=keyboard)
            elif operation == 'sell':
                rub_amount = amount * mock_btc_rate
                bot.send_message(chat_id, f'✅ {amount} BTC = {round(rub_amount)} RUB\n\n'
                                          f'Для продажи {amount} BTC отправьте BTC на адрес:\n'
                                          f'<b>{btc_address}</b>', parse_mode="Html")
                keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
                keyboard.add(*[types.KeyboardButton(name) for name in ['✅ Подтвердить', '❌ Отказаться']])
                bot.send_message(chat_id, 'Выберите действие:', reply_markup=keyboard)
    else:
        sent = bot.send_message(chat_id, '❌ <b>Введите корректную сумму</b>\nНапример: 1000', parse_mode="Html")
        bot.register_next_step_handler(sent, process_amount, operation)


# Обработчик текстовых сообщений
@bot.message_handler(content_types=["text"])
def handle_text(message):
    chat_id = message.chat.id
    user_id = str(chat_id)

    if message.text == '💼 Кошелек':
        balance = user_balances.get(user_id, {'btc': 0.0, 'rub': 0.0})
        keyboard = types.InlineKeyboardMarkup()
        keyboard.add(
            *[types.InlineKeyboardButton(text=name, callback_data=name) for name in ['📉 Вывести BTC', '📈 Внести BTC']])
        bot.send_message(chat_id, f'<b>💼 Кошелек</b>\n\n'
                                  f'<b>Баланс:</b> {balance["btc"]} BTC (~{round(balance["btc"] * mock_btc_rate)} RUB)\n'
                                  f'<b>Внесено:</b> {balance["btc"]} BTC\n'
                                  f'<b>Выведено:</b> 0.0 BTC', reply_markup=keyboard, parse_mode="Html")

    elif message.text == '📊 Обмен BTC':
        keyboard = types.InlineKeyboardMarkup()
        keyboard.add(*[types.InlineKeyboardButton(text=name, callback_data=name) for name in ['📈 Купить', '📉 Продать']])
        bot.send_message(chat_id, f'📊 <b>Купить/Продать BTC</b>\n\n'
                                  f'Курс: 1 BTC = {mock_btc_rate} RUB\n'
                                  'Выберите действие:', reply_markup=keyboard, parse_mode="Html")

    elif message.text == '🚀 О сервисе':
        bot.send_message(chat_id, '🚀 <b>О сервисе</b>\n\n'
                                  'Это учебный обменник для изучения работы с Bitcoin.\n'
                                  'Пределы операций: 500–20000 RUB за транзакцию.\n'
                                  'Все операции имитируются, деньги не переводятся!', parse_mode="Html")

    elif message.text == '✅ Подтвердить':
        keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
        keyboard.add(*[types.KeyboardButton(name) for name in ['💼 Кошелек', '📊 Обмен BTC', '🚀 О сервисе']])
        bot.send_message(chat_id, '✅ Операция успешно завершена (имитация).', reply_markup=keyboard, parse_mode="Html")
        # Обновляем баланс (заглушка)
        user_id = str(chat_id)
        if user_id not in user_balances:
            user_balances[user_id] = {'btc': 0.0, 'rub': 0.0}
        user_balances[user_id]['btc'] += 0.001  # Пример: добавляем 0.001 BTC

    elif message.text == '❌ Отказаться':
        keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
        keyboard.add(*[types.KeyboardButton(name) for name in ['💼 Кошелек', '📊 Обмен BTC', '🚀 О сервисе']])
        bot.send_message(chat_id, '⚠️ Операция отменена.', reply_markup=keyboard, parse_mode="Html")


# Обработчик inline-кнопок
@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    chat_id = call.message.chat.id
    if call.data == '📈 Купить':
        sent = bot.send_message(chat_id, f'📈 <b>Купить BTC</b>\n\n'
                                         f'Введите сумму в RUB (500–20000):\n'
                                         f'Курс: 1 BTC = {mock_btc_rate} RUB', parse_mode="Html")
        bot.register_next_step_handler(sent, process_amount, 'buy')

    elif call.data == '📉 Продать':
        user_id = str(chat_id)
        balance = user_balances.get(user_id, {'btc': 0.0, 'rub': 0.0})
        if balance['btc'] < 0.0008:
            keyboard = types.InlineKeyboardMarkup()
            keyboard.add(*[types.InlineKeyboardButton(text=name, callback_data=name) for name in ['📈 Купить']])
            bot.send_message(chat_id, '⚠️ <b>Недостаточно BTC</b>\nМин. сумма: 0.0008 BTC',
                             reply_markup=keyboard, parse_mode="Html")
        else:
            sent = bot.send_message(chat_id, f'📉 <b>Продать BTC</b>\n\n'
                                             f'Введите сумму в BTC:\n'
                                             f'Курс: 1 BTC = {mock_btc_rate} RUB', parse_mode="Html")
            bot.register_next_step_handler(sent, process_amount, 'sell')

    elif call.data == '📉 Вывести BTC':
        user_id = str(chat_id)
        balance = user_balances.get(user_id, {'btc': 0.0, 'rub': 0.0})
        if balance['btc'] < 0.0008:
            keyboard = types.InlineKeyboardMarkup()
            keyboard.add(*[types.InlineKeyboardButton(text=name, callback_data=name) for name in ['📈 Купить']])
            bot.send_message(chat_id, '⚠️ <b>Недостаточно BTC</b>\nМин. сумма: 0.0008 BTC',
                             reply_markup=keyboard, parse_mode="Html")
        else:
            bot.send_message(chat_id, f'📉 <b>Вывести BTC</b>\n\n'
                                      f'Переведите BTC на адрес:\n<b>{btc_address}</b>', parse_mode="Html")

    elif call.data == '📈 Внести BTC':
        bot.send_message(chat_id, f'📈 <b>Внести BTC</b>\n\n'
                                  f'Переведите BTC на адрес:\n<b>{btc_address}</b>\n'
                                  'После подтверждения (имитация) BTC появятся на балансе.', parse_mode="Html")


# Настройка webhook
bot.remove_webhook()
bot.set_webhook(url=WEBHOOK_URL_BASE + WEBHOOK_URL_PATH, certificate=open(WEBHOOK_SSL_CERT, 'r'))

cherrypy.config.update({
    'server.socket_host': WEBHOOK_LISTEN,
    'server.socket_port': WEBHOOK_PORT,
    'server.ssl_module': 'builtin',
    'server.ssl_certificate': WEBHOOK_SSL_CERT,
    'server.ssl_private_key': WEBHOOK_SSL_PRIV
})

cherrypy.quickstart(WebhookServer(), WEBHOOK_URL_PATH, {'/': {}})