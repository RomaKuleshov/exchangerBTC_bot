# Telegram-бот обменник для покупки и продажи Bitcoin (BTC) за рубли (RUB). 

### Настройка
1. **Получение токена**:
   - Создайте бота в Telegram через `@BotFather` и получите токен.
   - Вставьте токен в переменную `token` в файле `main.py`.

2. **Установка зависимостей**:
   - Разместите скрипт на сервере с установленным Python.
   - Установите необходимые библиотеки:
     ```bash
     pip install pyTelegramBotAPI cherrypy
     ```

3. **Настройка SSL**:
   - Создайте самоподписанный SSL-сертификат (см. инструкции в оригинальном мануале).
   - Укажите пути к файлам `server.crt` и `server.key` в `main.py`.

4. **Настройка сервера**:
   - Укажите IP-адрес вашего сервера в переменной `WEBHOOK_HOST` в `main.py`.
   - Откройте порт 443 на сервере:
     ```bash
     netsh advfirewall firewall add rule name="open 443 port" protocol=TCP localport=443 action=allow dir=IN
     ```

5. **Запуск**:
   - Запустите скрипт `main.py` через Python:
     ```bash
     python main.py
     ```
   - Бот начнет работать в Telegram.

### Ограничения
- Это проект, не предназначенный для реального использования.
- Отсутствует интеграция с реальными API бирж Binance, Coinbase или блокчейном.

## План по развитию
Подключение API криптовалютных бирж, таких как:
- [Binance API](https://binance-docs.github.io/apidocs/spot/en/)
- [Coinbase API](https://docs.cdp.coinbase.com/)