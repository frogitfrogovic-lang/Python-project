#Импортирование

import telebot
from telebot import types
import requests

API_TOKEN = '8436955856:AAHCLGAOwOzWxnYxhcGxlHLw-OfN6ag8m4c'
bot = telebot.TeleBot(API_TOKEN)

user_data = {}

#Создание клавиатуры

def main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard = True, row_width = 2)
    buttons= [ "Поиск по ингридиентам",
               "Случайный рецепт",
               "Избранное",
               "Мои рецепты",
               "Список покупок"]
               
    markup.add(*buttons)

    return markup
               
    
#Работа кнопки start

@bot.message_handler(commands=['start'])
def send_start(message):
    bot.send_message(message.chat.id,
                     "Приветсвую вас в кулинарном боте! Я помогу вам найти рецепты. Выберите дейтвие:",
                     reply_markup = main_keyboard())

#Получение категорий через API рецептов

def get_categories():
    url = "https://www.themealdb.com/api/json/v1/1/list.php?c=list"
    response = requests.get(url).json()
    return [category['strCategory'] for category in response['meals']]
print(get_categories())



#Поиск по ингридиентам  
@bot.message_handler(func = lambda message: message.text == "Поиск по ингридиентам")  
def ask_ingredients(message):  
    msg = bot.send_message(message.chat.id, "Введите ингриденты через пробел: ")  
    bot.register_next_step_handler(msg, process_ingridients)  
def process_ingridients(message):  
    ingridients = message.text.split() # наше сообщение и превратит в список  
    url = f"https://www.themealdb.com/api/json/v1/1/filter.php?i={ingridients[0].strip()}"   
    response = requests.get(url).json()  
    if response['meals']:  
        for meal in response['meals'][:5]:  
             bot.send_message(  
                message.chat.id,  
                f"{meal['strMeal']}\n[https://www.themealdb.com/meal/{meal['idMeal']}"   
            )  
    else:  
        bot.send_message(  
                message.chat.id, "По вашему запросу, ничего не найдено")  
# Поиск по категории  
@bot.message_handler(func = lambda message: message.text == "Поиск по категории")  
def choose_category(message):  
    categories = get_categories()  
    murkup = types.InlineKeyboardMarkup()
    for c in categories:
        murkup.add(types.InlineKeyboardButton(c, callback_data = c))
    bot.send_message(message.chat.id, "Выберите категорию: ", reply_markup =murkup)

@bot.callback_query_handler(func = lambda call: True)
def send_recipes_category(call):
    category = call.data
    url = f"https://www.themealdb.com/api/json/v1/1/filter.php?c={category}"
    response = requests.get(url).json()
    for meal in response["meals"][:5]:
        bot.send_message(
            call.message.chat.id,
            f"{meal['strMeal']}\n[https://www.themealdb.com/meal/{meal['idMeal']}"
            )

@bot.message_handler(func = lambda message: message.text == "Случайный рецепт")
def random(message):
    url = f"https://www.themealdb.com/api/json/v1/1/random.php"
    response = requests.get(url).json()['meals'][0]
    markup = recipe_buttons(response['idMeal'])
    text = ""
    text += f"{ response['strMeal']}\n"
    text += f"{ response['strMealThumb']}\n"
    text += f"{ response['strInstructions']}\n"
    bot.send_message(message.chat.id, text,reply_markup = markup)

#Создание кнопок для рецептов

def recipe_buttons(reciple_id):
    markup = types.InlineKeyboardMarkup(row_width = 2)
    buttons = [
        types.InlineKeyboardButton("Сохранить", callback_data = f"save_{reciple_id}"),
        types.InlineKeyboardButton("Добавить ингридиенты в список покупок", callback_data = f"list_{reciple_id}"),
        types.InlineKeyboardButton("Ингридиенты", callback_data = f"ing_{reciple_id}"),
        ]
    





bot.polling()
