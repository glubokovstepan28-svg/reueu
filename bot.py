print("=" * 50)
print("🚀 БОТ ДЛЯ РАСПИСАНИЯ ОКЭИ")
print("=" * 50)

import sys
import time

# Проверяем библиотеки
try:
    import requests
    from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
    from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
    from bs4 import BeautifulSoup
    import re
    from datetime import datetime
    print("✅ Все библиотеки установлены!")
except ImportError as e:
    print(f"❌ Ошибка: {e}")
    input("Нажмите Enter для выхода...")
    sys.exit()

# 🔑 ВАШ ТОКЕН БОТА
BOT_TOKEN = "8412582754:AAFb4KOsxNzLj3v8qRUWIVpop2uOFGXy3yY"

class ScheduleParser:
    def __init__(self):
        self.url = "https://oksei.ru/studentu/raspisanie_uchebnykh_zanyatij?group=2%D0%B01"
        self.days_mapping = {
            0: 'Понедельник', 1: 'Вторник', 2: 'Среда',
            3: 'Четверг', 4: 'Пятница', 5: 'Суббота', 6: 'Воскресенье'
        }
    
    def get_schedule(self):
        try:
            response = requests.get(self.url, timeout=15, verify=False)
            response.encoding = 'utf-8'
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                table = soup.find('table')
                
                if table:
                    return self.parse_table_html_fixed(table)
                else:
                    return "❌ Таблица не найдена"
            else:
                return f"❌ Ошибка доступа: {response.status_code}"
                
        except Exception as e:
            return f"❌ Ошибка: {str(e)}"
    
    def get_today_schedule(self):
        try:
            response = requests.get(self.url, timeout=15, verify=False)
            response.encoding = 'utf-8'
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                table = soup.find('table')
                
                if table:
                    return self.parse_today_table_html_fixed(table)
                else:
                    return "❌ Таблица не найдена"
            else:
                return f"❌ Ошибка доступа: {response.status_code}"
                
        except Exception as e:
            return f"❌ Ошибка: {str(e)}"
    
    def parse_table_html_fixed(self, table):
        """Парсинг с учетом HTML-разметки и тегов <br>"""
        try:
            rows = table.find_all('tr')
            schedule_text = "📚 РАСПИСАНИЕ ОКЭИ (2а1)\n══════════════════\n\n"
            
            for i, row in enumerate(rows[1:], 1):
                cells = row.find_all(['td', 'th'])
                
                if len(cells) >= 2:
                    day = cells[0].get_text(strip=True)
                    # Получаем HTML-содержимое второй ячейки
                    subjects_html = str(cells[1])
                    
                    schedule_text += f"📅 {day.upper()}\n"
                    schedule_text += "────────────────────────────────────────\n"
                    
                    # Обрабатываем HTML-контент
                    pairs = self.parse_html_content(subjects_html)
                    
                    for pair in pairs:
                        if pair.strip():
                            schedule_text += f"{pair}\n"
                    
                    schedule_text += "\n"
            
            schedule_text += f"🕐 Обновлено: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
            return schedule_text
            
        except Exception as e:
            return f"❌ Ошибка парсинга: {str(e)}"
    
    def parse_today_table_html_fixed(self, table):
        """Парсинг на сегодня с учетом HTML"""
        try:
            rows = table.find_all('tr')
            today_weekday = datetime.now().weekday()
            today_russian = self.days_mapping[today_weekday]
            
            if today_weekday == 6:
                return "🎉 Сегодня воскресенье - выходной день!"
            
            today_date = datetime.now().strftime("%d.%m.%Y")
            schedule_text = f"📅 РАСПИСАНИЕ НА СЕГОДНЯ ({today_date})\n"
            schedule_text += f"📋 {today_russian.upper()}\n════════════════\n\n"
            
            found_today = False
            for i, row in enumerate(rows[1:], 1):
                cells = row.find_all(['td', 'th'])
                
                if len(cells) >= 2:
                    day = cells[0].get_text(strip=True)
                    
                    if day.lower() == today_russian.lower():
                        subjects_html = str(cells[1])
                        pairs = self.parse_html_content(subjects_html)
                        
                        for pair in pairs:
                            if pair.strip():
                                schedule_text += f"{pair}\n"
                        
                        found_today = True
                        break
            
            if not found_today:
                schedule_text += f"❌ Расписание на {today_russian} не найдено\n"
            
            schedule_text += f"\n🕐 Обновлено: {datetime.now().strftime('%H:%M')}"
            return schedule_text
            
        except Exception as e:
            return f"❌ Ошибка: {str(e)}"
    
    def parse_html_content(self, html_content):
        """Парсит HTML-контент, объединяя разорванные строки"""
        try:
            # Создаем BeautifulSoup объект из HTML
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Заменяем <br> теги на специальный маркер
            for br in soup.find_all('br'):
                br.replace_with(' ||BR|| ')
            
            # Получаем текст с маркерами
            text_with_markers = soup.get_text()
            
            # Разбиваем по номерам пар
            pairs = re.split(r'(?=\d+\.)', text_with_markers)
            
            result = []
            for pair in pairs:
                if pair.strip() and not pair.strip().isdigit():
                    # Объединяем разорванные части
                    pair = self.fix_broken_pair(pair)
                    result.append(pair)
            
            return result
            
        except Exception as e:
            return [html_content]
    
    def fix_broken_pair(self, pair):
        """Исправляет разорванную пару"""
        # Заменяем маркеры переносов на пробелы
        pair = pair.replace('||BR||', ' ')
        
        # Объединяем МДК с цифрами
        pair = re.sub(r'МДК\s+(\d+\.\d+)', r'МДК \1', pair)
        pair = re.sub(r'МДК\s+(\d+)', r'МДК \1', pair)
        
        # Объединяем "Аудитория" с номерами
        pair = re.sub(r'Аудитория\s+(\d+)', r'Аудитория \1', pair)
        
        # Убираем лишние пробелы
        pair = re.sub(r'\s+', ' ', pair)
        pair = pair.strip()
        
        # Обрабатываем РОВ
        if '-РОВ' in pair:
            pair = pair.replace('-РОВ', '-\n   РОВ-')
        
        return pair

def get_main_keyboard():
    """Клавиатура с подсказкой под сообщением"""
    keyboard = [
        [KeyboardButton("📅 Сегодня"), KeyboardButton("📚 Вся неделя")],
        [KeyboardButton("🔔 Звонки"), KeyboardButton("🆘 Помощь")]
    ]
    return ReplyKeyboardMarkup(
        keyboard, 
        resize_keyboard=True,
        input_field_placeholder="Выберите действие или введите команду..."
    )

parser = ScheduleParser()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user = update.effective_user
    keyboard = get_main_keyboard()
    
    await update.message.reply_text(
        f"👋 Здарова заебал, {user.first_name}!\n\n"
        "Я раб Степун для расписания ОКЭИ (группа 2а1).\n\n"
        "📋 Используй кнопки ниже или команды:\n"
        "/today - Расписание на сегодня\n"
        "/schedule - Вся неделя\n"
        "/help - Помощь\n\n"
        "⚡ Данные загружаются с официального сайта",
        reply_markup=keyboard
    )

async def schedule_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /schedule"""
    await update.message.reply_text("⏳ Загружаю расписание на всю неделю...")
    
    schedule_data = parser.get_schedule()
    await update.message.reply_text(schedule_data, reply_markup=get_main_keyboard())

async def today_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /today"""
    await update.message.reply_text("⏳ Загружаю расписание на сегодня...")
    
    schedule_data = parser.get_today_schedule()
    await update.message.reply_text(schedule_data, reply_markup=get_main_keyboard())

async def bells_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик кнопки звонков"""
    bells_schedule = """
🔔 РАСПИСАНИЕ ЗВОНКОВ ОКЭИ
      понедельник
1 пара: 8:30 - 10:00
2 пара: 10:10 - 11:40  
3 пара: 12:00 - 13:30
4 пара: 13:45 - 15:55
5 пара: 16:05 - 17:35
6 пара: 17:40 - 19:10
        будни
1 пара: 8:30 - 10:00
2 пара: 10:10 - 11:40  
3 пара: 12:00 - 13:30
4 пара: 14:00 - 15:30
5 пара: 15:40 - 17:10
6 пара: 17:15 - 18:45
    """
    await update.message.reply_text(bells_schedule, reply_markup=get_main_keyboard())

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    help_text = """
📖 **ПОМОЩЬ ПО КОМАНДАМ:**

/schedule - Полное расписание занятий
/today - Расписание на сегодня  
/help - Показать эту справку

🔧 **Особенности:**
- Расписание для группы 2а1
- Данные загружаются с сайта ОКЭИ
- Учитывает специальные случаи (РОВ и др.)
    """
    await update.message.reply_text(help_text, reply_markup=get_main_keyboard())

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений (кнопок)"""
    text = update.message.text
    
    if text == "📅 Сегодня":
        await today_command(update, context)
    elif text == "📚 Вся неделя":
        await schedule_command(update, context)
    elif text == "🔔 Звонки":
        await bells_command(update, context)
    elif text == "🆘 Помощь":
        await help_command(update, context)
    else:
        await update.message.reply_text(
            "Используйте кнопки ниже или команды:\n"
            "/today - на сегодня\n"
            "/schedule - вся неделя",
            reply_markup=get_main_keyboard()
        )

def main():
    """Основная функция"""
    try:
        print("🔄 Запускаю бота...")
        time.sleep(1)
        
        application = Application.builder().token(BOT_TOKEN).build()
        
        application.add_handler(CommandHandler("start", start))
        application.add_handler(CommandHandler("schedule", schedule_command))
        application.add_handler(CommandHandler("today", today_command))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        
        print("✅ Бот успешно запущен!")
        print("📱 Напишите боту в Telegram команду /start")
        print("⏹️ Для остановки нажмите Ctrl+C")
        print("-" * 50)
        
        application.run_polling()
        
    except Exception as e:
        print(f"❌ Ошибка при запуске: {e}")
        input("Нажмите Enter для выхода...")

if __name__ == "__main__":
    main()