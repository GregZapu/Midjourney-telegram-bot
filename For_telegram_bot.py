import os
import telebot
import requests
import json
import time
from datetime import datetime # type: ignore
import psycopg2
from telebot import types
from telebot.types import LabeledPrice
from dotenv import load_dotenv
from io import BytesIO
from PIL import Image

#Функиция для генерации промпта
def imagine(prompt, version, speed):
    endpoint = "https://api.midjourneyapi.xyz/mj/v2/imagine"

    if speed == "relax":
    
        headers = {
            "X-API-KEY": API_KEY
        }
    else:
        headers = {
            "X-API-KEY": FAST_API_KEY
        }
    
    data = {
        "prompt": f"{prompt} --v {version}",
        "aspect_ratio": "1:1",
        "process_mode": f"{speed}",
        "webhook_endpoint": "",
        "webhook_secret": ""
    }
    
    response = requests.post(endpoint, headers=headers, json=data)
    return (response.status_code, response.json())

#Функция для реролла картинки
def reroll(task_id, prompt, speed):
    endpoint = "https://api.midjourneyapi.xyz/mj/v2/reroll"
    
    if speed == "r":
    
        headers = {
            "X-API-KEY": API_KEY
        }
    else:
        headers = {
            "X-API-KEY": FAST_API_KEY
        }
    
    data = {
        "origin_task_id": f"{task_id}",
        "prompt": f"{prompt}",
        "aspect_ratio": "1:1"
    }
    
    response = requests.post(endpoint, headers=headers, json=data)
    
    return (response.status_code, response.json())
#Функция для увеличения части изображения
def upscale(variant, task_id, speed):
    endpoint = "https://api.midjourneyapi.xyz/mj/v2/upscale"
    
    if speed == "r":
    
        headers = {
            "X-API-KEY": API_KEY
        }
    else:
        headers = {
            "X-API-KEY": FAST_API_KEY
        }
    
    data = {
        "origin_task_id": f"{task_id}",
        "index": f"{variant}",
        "webhook_endpoint": "",
        "webhook_secret": ""
    }
    
    response = requests.post(endpoint, headers=headers, json=data)
    
    return (response.status_code, response.json())

#Функция для вариации изображения
def variation(variant, task_id, prompt, speed):
    endpoint = "https://api.midjourneyapi.xyz/mj/v2/variation"
    
    if speed == "r":
    
        headers = {
            "X-API-KEY": API_KEY
        }
    else:
        headers = {
            "X-API-KEY": FAST_API_KEY
        }
    
    data = {
        "origin_task_id": f"{task_id}",
        "index": f"{variant}",
        "prompt": f"{prompt}",
        "aspect_ratio": "1:1",
        "webhook_endpoint": "",
        "webhook_secret": ""
    }
    
    response = requests.post(endpoint, headers=headers, json=data)

    return (response.status_code, response.json())

def prompt_check(task):
    if "--v" in task:
        return {"ErrorMessage": "Banned prompt"}
    endpoint = "https://api.midjourneyapi.xyz/mj/v2/validation"
    
    
    data = {
        "prompt": f"{task}"
    }
    
    response = requests.post(endpoint, json=data)
    
    return response.json()

#Функция для получения изображения
def fetch(imagined):
    global file_writing
    endpoint = "https://api.midjourneyapi.xyz/mj/v2/fetch"
 
    data = {
        "task_id": imagined['task_id']
    } 
        
    response = requests.post(endpoint, json=data)
    image = response.json()
    while image["status"] != "finished":
        endpoint = "https://api.midjourneyapi.xyz/mj/v2/fetch"
 
        data = {
            "task_id": imagined['task_id']
        } 
            
        response = requests.post(endpoint, json=data)
        image = response.json()
        time.sleep(1)

    image = image['task_result']
    url = image["image_url"]
    resp = requests.get(url)
    im = Image.open(BytesIO(resp.content))
    return im


#Функция для получения информации о пользователе из бд
def get_user_info(user_name):
    con = psycopg2.connect(user="postgres",
                            password="fvLNfuOhMlEETiWBtYHGnmJhhwEmrPFq",
                            host="monorail.proxy.rlwy.net",
                            port="40307",
                            database="railway")
    cur = con.cursor()
    
    cur.execute("""SELECT user_id, user_credits, user_last_task, user_last_prompt, user_mj_version, user_gen_speed FROM User_info
                WHERE user_id = %s
                """, (str(user_name),))
    result = cur.fetchall()
    cur.close()
    con.close()
    return result

#Функция для добавления пользователя в бд
def add_user(user_name):
    con = psycopg2.connect(user="postgres",
                            password="fvLNfuOhMlEETiWBtYHGnmJhhwEmrPFq",
                            host="monorail.proxy.rlwy.net",
                            port="40307",
                            database="railway")
    cur = con.cursor()

    cur.execute("""INSERT INTO User_info(user_id,user_credits,user_mj_version,user_gen_speed) 
                         VALUES(%s,3,'5.2','fast')
                """, (str(user_name),))
    con.commit()
    cur.close()
    con.close()

#Функция для создания большой клавиатуры
def create_big_keyboard(task_id, creation_time, user_mj_version, user_speed):
    button_u1 = types.InlineKeyboardButton('U1', callback_data=f'U1 {task_id} u {creation_time} {user_mj_version} {user_speed[0]}')
    button_u2 = types.InlineKeyboardButton('U2', callback_data=f'U2 {task_id} u {creation_time} {user_mj_version} {user_speed[0]}')
    button_u3 = types.InlineKeyboardButton('U3', callback_data=f'U3 {task_id} u {creation_time} {user_mj_version} {user_speed[0]}')
    button_u4 = types.InlineKeyboardButton('U4', callback_data=f'U4 {task_id} u {creation_time} {user_mj_version} {user_speed[0]}')
    button_v1 = types.InlineKeyboardButton('V1', callback_data=f'V1 {task_id} {creation_time} {user_mj_version} {user_speed[0]}')
    button_v2 = types.InlineKeyboardButton('V2', callback_data=f'V2 {task_id} {creation_time} {user_mj_version} {user_speed[0]}')
    button_v3 = types.InlineKeyboardButton('V3', callback_data=f'V3 {task_id} {creation_time} {user_mj_version} {user_speed[0]}')
    button_v4 = types.InlineKeyboardButton('V4', callback_data=f'V4 {task_id} {creation_time} {user_mj_version} {user_speed[0]}')
    button_r = types.InlineKeyboardButton('🔄', callback_data=f'reroll {task_id} {user_mj_version} {user_speed}')
    button_img = types.InlineKeyboardButton('New', callback_data='new')

    keyboard = types.InlineKeyboardMarkup(row_width=5)
    keyboard.add(button_u1, button_u2, button_u3, button_u4, button_r)
    keyboard.add(button_v1, button_v2, button_v3, button_v4, button_img)

    return keyboard

#Функция для создания малой клавиатуры
def create_small_keyboard():
    button_img = types.InlineKeyboardButton('New', callback_data='new')

    keyboard = types.InlineKeyboardMarkup(row_width=1)
    keyboard.add(button_img)

    return keyboard

def upscale_pic_button(upscale_image_index, message, user_mj_version, user_speed):
    if message.from_user.id not in currently_drawing:
        currently_drawing.append(message.from_user.id)

        bot_message = bot.send_message(message.message.chat.id, "Ваш запрос генерируется🔎")

        image = fetch({"task_id": f"{message.data.split()[1]}"})

        if str(upscale_image_index) == "1":
            res = image.crop((0, 0, 1024, 1024))
        elif str(upscale_image_index) == "2":
            res = image.crop((1024, 0, 2048, 1024))
        elif str(upscale_image_index) == "3":
            res = image.crop((0, 1024, 1024, 2048))
        elif str(upscale_image_index) == "4":
            res = image.crop((1024, 1024, 2048, 2048))

        sm_keyboard = create_small_keyboard()

        bot.edit_message_text(f"Вот результат увеличения картинки", message.message.chat.id, bot_message.message_id)
        bot.send_photo(message.message.chat.id, res, reply_markup=sm_keyboard)
        currently_drawing.remove(message.from_user.id)
    else:
        bot_message = bot.send_message(message.message.chat.id, "❌ Вы не можете отправлять два запроса одновременно")


def variation_pic_button(variation_image_index, message, user_mj_version, user_speed):
    if message.from_user.id not in currently_drawing:
        if len(currently_drawing) < 42:
            user_info = get_user_info(message.from_user.id)
            payment  = pay_for_use(message.from_user.id, "variation", user_mj_version, user_speed)
            if payment[0] == True:
                if user_info[0][3] != None and message.from_user.id:
                    currently_drawing.append(message.from_user.id)
                    bot_message = bot.send_message(message.message.chat.id, "Ваш запрос генерируется🔎")

                    variated = variation(variation_image_index, message.data.split()[1], user_info[0][3], user_speed)
                    if variated[0] == 200:
                        image = fetch(variated[1])

                        con = psycopg2.connect(user="postgres",
                            password="fvLNfuOhMlEETiWBtYHGnmJhhwEmrPFq",
                            host="monorail.proxy.rlwy.net",
                            port="40307",
                            database="railway")
                        cur = con.cursor()

                        cur.execute("""UPDATE User_info
                                    SET user_last_task = %s
                                    WHERE user_id = %s
                                    """, (variated[1]["task_id"], str(message.from_user.id)))
                        
                        con.commit()
                        cur.close()
                        con.close()

                        big_keyboard = create_big_keyboard(variated[1]["task_id"], int(time.time()), user_info[0][4], user_info[0][5])

                        bot.edit_message_text(f"Вот измененный результат по запросу: {user_info[0][3]}", message.message.chat.id, bot_message.message_id)
                        bot.send_photo(message.message.chat.id, image, reply_markup=big_keyboard)

                    else:
                        bot.send_message(message.from_user.id, "❌ Вы превысили лимит времени между генирацией изображения\
                                        и вариацией, пожалуйста, сгенерируйте новое изображение")
                else:
                    bot.send_message(message.message.chat.id, "❌ Кажется вы не сгенерировали ни одного изображения")
            else:
                bot.send_message(message.message.chat.id, "❌ У вас не хватает токенов, токены можно купить в магазине")
        else:
            bot.send_message(message.message.chat.id, " ❌ Сейчас много запросов от пользователей, попробуйте заново через пару минут")
    else:
        bot.send_message(message.message.chat.id, " ❌ Вы не можете отправлять два запроса одновременно")
    currently_drawing.remove(message.from_user.id)

def reroll_pic_button(message, user_mj_version, user_speed):
    if message.from_user.id not in currently_drawing:
        if len(currently_drawing) < 42:
            user_info = get_user_info(message.from_user.id)
            payment  = pay_for_use(message.from_user.id, "reroll", user_mj_version, user_speed)
            if payment[0] == True:
                if user_info[0][3] != None and message.from_user.id:
                    currently_drawing.append(message.from_user.id)
                    bot_message = bot.send_message(message.message.chat.id, "Ваш запрос генерируется🔎")

                    rerolled = reroll(message.data.split()[1], user_info[0][3], user_speed)
                    if rerolled[0] == 200:
                        image = fetch(rerolled[1])

                        con = psycopg2.connect(user="postgres",
                            password="fvLNfuOhMlEETiWBtYHGnmJhhwEmrPFq",
                            host="monorail.proxy.rlwy.net",
                            port="40307",
                            database="railway")
                        cur = con.cursor()

                        cur.execute("""UPDATE User_info
                                    SET user_last_task = %s
                                    WHERE user_id = %s
                                    """, (rerolled[1]["task_id"], str(message.from_user.id)))
                        
                        con.commit()
                        cur.close()
                        con.close()

                        big_keyboard = create_big_keyboard(rerolled[1]["task_id"], int(time.time()), user_info[0][4], user_info[0][5])

                        bot.edit_message_text(f"Вот измененный результат по запросу: {user_info[0][3]}", message.message.chat.id, bot_message.message_id)
                        bot.send_photo(message.message.chat.id, image, reply_markup=big_keyboard)
                    else:
                        bot.send_message(message.from_user.id, "❌ Вы превысили лимит времени между генерацией изображеня и рероллом, создайте новое изображение", reply_markup=small_keyboard)
                else:
                    bot.send_message(message.message.chat.id, "❌ Кажется вы не сгенерировали ни одного изображения")
            else:
                bot.send_message(message.message.chat.id, "❌ У вас не хватает токенов, токены можно купить в магазине")
        else:
            bot.send_message(message.message.chat.id, " ❌ Сейчас много запросов от пользователей, попробуйте заново через пару минут")
    else:
        bot.send_message(message.message.chat.id, " ❌ Вы не можете отправлять два запроса одновременно")
    currently_drawing.remove(message.from_user.id)
    
def ask_prompt_button(message):
    if message.from_user.id not in currently_drawing:
        if len(currently_drawing) < 42:
            bot.send_message(message.message.chat.id, 'Пришли промпт для картинки')
            bot.register_next_step_handler(message.message, imagine_pic)
            currently_drawing.append(message.from_user.id)
        else:
            bot.send_message(message.message.chat.id, " ❌ Сейчас много запросов от пользователей, попробуйте заново через пару минут")
    else:
        bot.send_message(message.message.chat.id, "❌ Вы не можете отправлять два запроса одновременно")

def invoice_send(message, purchase_cost):
    price60 = [LabeledPrice(label='100 токенов', amount=7000), LabeledPrice('Комиссия', 0)]
    price120 = [LabeledPrice(label='200 токенов', amount=14000), LabeledPrice('Комиссия', 0)]
    price360 = [LabeledPrice(label='600 токенов', amount=42000), LabeledPrice('Комиссия', 0)]
    price720 = [LabeledPrice(label='1200 токенов', amount=84000), LabeledPrice('Комиссия', 0)]
    if str(purchase_cost) == "70":
        price = price60
        token_count = 100
        res_cost = 70.00
    elif str(purchase_cost) == "140":
        price = price120
        token_count = 200
        res_cost = 140.00
    elif str(purchase_cost) == "420":
        price = price360
        token_count = 600
        res_cost = 420.00
    elif str(purchase_cost) == "840":
        price = price720
        token_count = 1200
        res_cost = 840.00
    bot.send_invoice(
        message.chat.id,  #chat_id
        f'{token_count} токенов', #title
        f'{token_count} токенов для генерации изображений', #description
        'HAPPY FRIDAYS COUPON', #invoice_payload
        provider_token, #provider_token
        'RUB', #currency
        price, #prices
        photo_url='https://i.postimg.cc/L6rtfQhx/photo-5229150016508123746-y-Photoroom-png-Photoroom.png',
        photo_height=512,  # !=0/None or picture won't be shown
        photo_width=512,
        photo_size=512,
        need_email=True,
        send_email_to_provider=True,
        is_flexible=False,  # True If you need to set up Shipping Fee
        provider_data=json.dumps({
            "receipt": {
                "items": [
                    {
                        "description": f"{token_count} токенов для генерации",
                        "quantity": "1.00",
                        "amount": {"value": f"{res_cost}","currency": "RUB"},
                        "vat_code": 1
                    }
                ]
            }
        })
    )

def pay_for_use(user_id, task_type, user_mj_version, user_speed):
    global relax_generations_count
    cost = 0
    user_info = get_user_info(user_id)
    if task_type == "upscale":
        cost = 2
    elif task_type != "upscale":
        if str(user_mj_version) == "5.2" and str(user_speed) == "r":
            if relax_generations_count  >= 100:
                cost = 6
            else:
                cost = 3
        if str(user_mj_version) == "6" and str(user_speed) == "r":
            if relax_generations_count  >= 100:
                cost = 12
            else:
                cost = 6
        if str(user_mj_version) == "5.2" and str(user_speed) == "f":
            cost = 9
        if str(user_mj_version) == "6" and str(user_speed) == "f":
            cost = 14
        if str(user_mj_version) == "5.2" and str(user_speed) == "t":
            cost = 25
        if str(user_mj_version) == "6" and str(user_speed) == "t":
            cost = 40
    if int(user_info[0][1]) >= cost:
        if user_mj_version == "relax":
            relax_generations_count += 1
        con = psycopg2.connect(user="postgres",
                            password="fvLNfuOhMlEETiWBtYHGnmJhhwEmrPFq",
                            host="monorail.proxy.rlwy.net",
                            port="40307",
                            database="railway")
        cur = con.cursor()

        cur.execute("""UPDATE User_info
                    SET user_credits = user_credits - %s
                    WHERE user_id = %s
                    """, (cost, str(user_id)))
                
        con.commit()
        cur.close()
        con.close()
        return (True, cost)
    return (False, cost)
    #user_id, user_credits, user_last_task, user_last_prompt, user_mj_version, user_gen_speed

def cost_calculate(user_data):
    cost = 0
    if user_data[0][4] == "5.2" and user_data[0][5] == "relax":
        cost = 3
    elif user_data[0][4] == "6" and user_data[0][5] == "relax":
        cost = 6
    elif user_data[0][4] == "5.2" and user_data[0][5] == "fast":
        cost = 9
    elif user_data[0][4] == "6" and user_data[0][5] == "fast":
        cost = 14
    elif user_data[0][4] == "5.2" and user_data[0][5] == "turbo":
        cost = 25
    elif user_data[0][4] == "6" and user_data[0][5] == "turbo":
        cost = 40
    
    if user_data[0][5] == "relax" and relax_generations_count >= 100:
        cost = cost * 2
    return cost
        

load_dotenv()
token = os.getenv("BOT_TOKEN")
API_KEY = os.getenv("API_TOKEN")
FAST_API_KEY = os.getenv("FAST_API_TOKEN")
provider_token = os.getenv("PROVIDER_TOKEN")

bot = telebot.TeleBot(token)   

currently_drawing = []
relax_queue = 0
fast_queue = 0 
gods = [1623095664, 6908401634]
relax_generations_count = 0
file_writing = False

button_settings = types.InlineKeyboardButton('⚙ Настройки', callback_data='settings')
button_balance = types.InlineKeyboardButton('👤 Мой профиль', callback_data='balance')
button_info = types.InlineKeyboardButton('ℹ Инфо', callback_data='info')

button_buy60 = types.InlineKeyboardButton('70 рублей - 100 токенов', callback_data='buy 70')
button_buy120 = types.InlineKeyboardButton('140 рублей - 200 токенов', callback_data='buy 140')
button_buy360 = types.InlineKeyboardButton('420 рублей - 600 токенов', callback_data='buy 420')
button_buy720 = types.InlineKeyboardButton('840 рублей - 1200 токенов', callback_data='buy 840')

button_v1 = types.InlineKeyboardButton('V1', callback_data='V1')
button_v2 = types.InlineKeyboardButton('V2', callback_data='V2')
button_v3 = types.InlineKeyboardButton('V3', callback_data='V3')
button_v4 = types.InlineKeyboardButton('V4', callback_data='V4')
button_r = types.InlineKeyboardButton('🔄', callback_data='reroll')
button_img = types.InlineKeyboardButton('New', callback_data='new')

button_back = types.InlineKeyboardButton('Назад', callback_data='back')

first_keyboard = types.InlineKeyboardMarkup(row_width=1)
first_keyboard.add(button_img, button_settings, button_balance, button_info)

back_keyboard = types.InlineKeyboardMarkup(row_width=1)
back_keyboard.add(button_back)

store_keyboard = types.InlineKeyboardMarkup(row_width=1)
store_keyboard.add(button_buy60, button_buy120, button_buy360, button_buy720, button_back)

small_keyboard = types.InlineKeyboardMarkup(row_width=1)
small_keyboard.add(button_img)


@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_info = get_user_info(message.from_user.id)

    if len(user_info) == 0:
        bot.send_message(message.chat.id, f'👋Привет, новичок!\nЯ помогу тебе тут освоиться.\
                         Этот бот специализируется на генерации изображений с помощью Midjourney.', reply_markup=first_keyboard)
        add_user(message.from_user.id)
        if " " in message.text:
            refer_info = get_user_info(message.text.split()[1])
            if len(refer_info) != 0:
                con = psycopg2.connect(user="postgres",
                    password="fvLNfuOhMlEETiWBtYHGnmJhhwEmrPFq",
                    host="monorail.proxy.rlwy.net",
                    port="40307",
                    database="railway")
                cur = con.cursor()

                cur.execute("""UPDATE User_info
                                SET user_credits = user_credits + 3
                                WHERE user_id = %s
                                """, (message.text.split()[1],))

                con.commit()
                cur.close()
                con.close()
    else:
        bot.send_message(message.chat.id, f'👋Привет!\nЭтот бот специализируется на генерации изображений с помощью Midjourney.', reply_markup=first_keyboard)




@bot.callback_query_handler(func=lambda call: True)
def answer(call):
    #работа с кнопками U1 U2 U3 U4
    if call.data.split()[0] == "U1" or call.data.split()[0] == "U2" or call.data.split()[0] == "U3" or call.data.split()[0] == "U4":
        upscale_image_index = call.data.split()[0][1]
        pressed_already = call.data.split()[2]

        creation_time = int(call.data.split()[3])
        current_time = int(time.time())

        user_mj_version = call.data.split()[4]
        user_speed = call.data.split()[5]

        if current_time - creation_time < 3600:
            upscale_pic_button(upscale_image_index, call, user_mj_version, user_speed)
        else:
            bot.send_message(call.message.chat.id, "❌ Вы превысили лимит времени между генерацией и увеличением")
        if call.data[:2] == "U1" or "1" in pressed_already or current_time - creation_time >= 3600:
            button_u1 = types.InlineKeyboardButton('❌', callback_data='used')
        else:
            button_u1 = types.InlineKeyboardButton('U1', callback_data=f'U1 {call.data.split()[1]} {pressed_already}{upscale_image_index} {creation_time} {user_mj_version} {user_speed}')
        if call.data[:2] == "U2" or "2" in pressed_already or current_time - creation_time >= 3600:
            button_u2 = types.InlineKeyboardButton('❌', callback_data='used')
        else:
            button_u2 = types.InlineKeyboardButton('U2', callback_data=f'U2 {call.data.split()[1]} {pressed_already}{upscale_image_index} {creation_time} {user_mj_version} {user_speed}')
        if call.data[:2] == "U3" or "3" in pressed_already or current_time - creation_time >= 3600:
            button_u3 = types.InlineKeyboardButton('❌', callback_data='used')
        else:
            button_u3 = types.InlineKeyboardButton('U3', callback_data=f'U3 {call.data.split()[1]} {pressed_already}{upscale_image_index} {creation_time} {user_mj_version} {user_speed}')
        if call.data[:2] == "U4" or  "4" in pressed_already or current_time - creation_time >= 3600:
            button_u4 = types.InlineKeyboardButton('❌', callback_data='used')
        else:
            button_u4 = types.InlineKeyboardButton('U4', callback_data=f'U4 {call.data.split()[1]} {pressed_already}{upscale_image_index} {creation_time} {user_mj_version} {user_speed}')
        if current_time - creation_time < 3600:
            button_v1 = types.InlineKeyboardButton('V1', callback_data=f'V1 {call.data.split()[1]} {creation_time} {user_mj_version} {user_speed}')
            button_v2 = types.InlineKeyboardButton('V2', callback_data=f'V2 {call.data.split()[1]} {creation_time} {user_mj_version} {user_speed}')
            button_v3 = types.InlineKeyboardButton('V3', callback_data=f'V3 {call.data.split()[1]} {creation_time} {user_mj_version} {user_speed}')
            button_v4 = types.InlineKeyboardButton('V4', callback_data=f'V4 {call.data.split()[1]} {creation_time} {user_mj_version} {user_speed}')
        else:
            button_v1 = types.InlineKeyboardButton('❌', callback_data='used')
            button_v2 = types.InlineKeyboardButton('❌', callback_data='used')
            button_v3 = types.InlineKeyboardButton('❌', callback_data='used')
            button_v4 = types.InlineKeyboardButton('❌', callback_data='used')
        button_r = types.InlineKeyboardButton('🔄', callback_data=f'reroll {call.data.split()[1]} {user_mj_version} {user_speed[0]}')
        button_img = types.InlineKeyboardButton('New', callback_data='new')

        changed_keyboard = types.InlineKeyboardMarkup(row_width=5)
        changed_keyboard.add(button_u1, button_u2, button_u3, button_u4, button_r)
        changed_keyboard.add(button_v1, button_v2, button_v3, button_v4, button_img)

        bot.edit_message_reply_markup(chat_id=call.message.chat.id, message_id=call.message.id, reply_markup=changed_keyboard)

    #работа с кнопками V1 V2 V3 V4
    elif call.data.split()[0] == "V1" or call.data.split()[0] == "V2" or call.data.split()[0] == "V3" or call.data.split()[0] == "V4":
        creation_time = int(call.data.split()[2])
        current_time = int(time.time())
        user_mj_version = call.data.split()[3]
        user_speed = call.data.split()[4]
        variation_image_index = call.data[1]
        if current_time - creation_time < 3600:
            variation_pic_button(variation_image_index, call, user_mj_version, user_speed)
        else:
            bot.send_message(call.message.chat.id, "❌ Вы превысили лимит времени между генерацией и увеличением")
    
    #работа с кнопкой reroll
    elif call.data.split()[0] == "reroll":
        user_mj_version = call.data.split()[0][2]
        user_speed = call.data.split()[0][3]
        reroll_pic_button(call, user_mj_version, user_speed)
    
    elif call.data.split()[0] == "new":
        ask_prompt_button(call)
    
    elif call.data.split()[0] == "used":
        bot.send_message(call.message.chat.id, "❌ Вы не можете выполнить это действие")
    
    elif call.data.split()[0] == "balance":
        user_info = get_user_info(call.from_user.id)
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.id, text=f"• Ваш id: {call.from_user.id} \n• Ваша реферальная ссылка: https://t.me/GregZaps_bot?start={call.from_user.id} \n• Ваш баланс: {user_info[0][1]} токенов", reply_markup=back_keyboard)
    
    elif call.data.split()[0] == "store":
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.id, text="Здесь ты можешь купить токены для генерации.", reply_markup=store_keyboard)
    
    elif call.data.split()[0] == "back":
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.id, text="Этот бот специализируется на генерации изображений с помощью Midjourney.", reply_markup=first_keyboard)

    elif call.data.split()[0] == "info":
        with open("costs.txt", "r", encoding="utf8") as f:
            message_text = f.read()
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.id, text=f"{message_text}", reply_markup=back_keyboard)
    
    elif call.data.split()[0] == "settings" or call.data == "V 5.2" or call.data == "V 6" or call.data == "relax" or call.data == "fast" or call.data == "turbo":
        if call.data == "V 5.2" or call.data == "V 6":
            con = psycopg2.connect(user="postgres",
                            password="fvLNfuOhMlEETiWBtYHGnmJhhwEmrPFq",
                            host="monorail.proxy.rlwy.net",
                            port="40307",
                            database="railway")
            cur = con.cursor()

            cur.execute("""UPDATE User_info
                SET user_mj_version = %s
                WHERE user_id = %s
                """, (call.data.split()[1], str(call.from_user.id)))
                
            con.commit()
            cur.close()
            con.close()

        elif call.data == "relax" or call.data == "fast" or call.data == "turbo":
            con = psycopg2.connect(user="postgres",
                            password="fvLNfuOhMlEETiWBtYHGnmJhhwEmrPFq",
                            host="monorail.proxy.rlwy.net",
                            port="40307",
                            database="railway")
            
            cur = con.cursor()

            cur.execute("""UPDATE User_info
                SET user_gen_speed = %s
                WHERE user_id = %s
                """, (call.data, str(call.from_user.id)))
                
            con.commit()
            cur.close()
            con.close()

        user_data = get_user_info(call.from_user.id)
        if user_data[0][4] == "5.2":
            button_version5 = types.InlineKeyboardButton('V 5.2 ✅', callback_data='None')
        else:
            button_version5 = types.InlineKeyboardButton('V 5.2', callback_data='V 5.2')
        if user_data[0][4] == "6":
            button_version6 = types.InlineKeyboardButton('V 6 ✅', callback_data='None')
        else:
            button_version6 = types.InlineKeyboardButton('V 6', callback_data='V 6')

        if user_data[0][5] == "relax":
            button_relax = types.InlineKeyboardButton('relax ✅', callback_data='None')
        else:
            button_relax = types.InlineKeyboardButton('relax', callback_data='relax')

        if user_data[0][5] == "fast":
            button_fast = types.InlineKeyboardButton('fast ✅', callback_data='None')
        else:
            button_fast = types.InlineKeyboardButton('fast', callback_data='fast')
        
        if user_data[0][5] == "turbo":
            button_turbo = types.InlineKeyboardButton('turbo ✅', callback_data='None')
        else:
            button_turbo = types.InlineKeyboardButton('turbo', callback_data='turbo')

        settings_keyboard = types.InlineKeyboardMarkup(row_width=3)
        settings_keyboard.add(button_relax, button_fast, button_turbo)
        settings_keyboard.add(button_version5, button_version6, button_back)

        cost = cost_calculate(user_data)
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.id, text=f"Здесь ты можешь настроить версию и скорость генерации, цена за 1 генерацию - {cost} токенов", reply_markup=settings_keyboard)

    elif call.data.split()[0] == "buy":
        invoice_send(call.message, call.data.split()[1])
        
@bot.pre_checkout_query_handler(func=lambda query: True)
def checkout(pre_checkout_query):
    bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)

@bot.message_handler(content_types=['successful_payment'])
def got_payment(message):
    con = psycopg2.connect(user="postgres",
                            password="fvLNfuOhMlEETiWBtYHGnmJhhwEmrPFq",
                            host="monorail.proxy.rlwy.net",
                            port="40307",
                            database="railway")
    cur = con.cursor()
    
    if str(message.successful_payment.total_amount) == "7000":
        cur.execute("""UPDATE User_info
                    SET user_credits = user_credits + 100
                    WHERE user_id = %s
                    """, (str(message.from_user.id),))
    elif str(message.successful_payment.total_amount) == "14000":
        cur.execute("""UPDATE User_info
                    SET user_credits = user_credits + 200
                    WHERE user_id = %s
                    """, (str(message.from_user.id),))
    elif str(message.successful_payment.total_amount) == "42000":
        cur.execute("""UPDATE User_info
                    SET user_credits = user_credits + 600
                    WHERE user_id = %s
                    """, (str(message.from_user.id),))
    elif str(message.successful_payment.total_amount) == "84000":
        cur.execute("""UPDATE User_info
                    SET user_credits = user_credits + 1200
                    WHERE user_id = %s
                    """, (str(message.from_user.id),))
                    
    con.commit()
    cur.close()
    con.close()

    bot.send_message(message.chat.id, f"Ваш баланс успешно пополнен")


def imagine_pic(message):
        prompt_checking = prompt_check(message.text)
        if len(prompt_checking["ErrorMessage"]) == 0:
            user_info = get_user_info(message.from_user.id)
            payment  = pay_for_use(message.from_user.id, "imagine", user_info[0][4], user_info[0][5][0])
            if payment[0] == True:
                bot_message = bot.send_message(message.chat.id, "Ваш запрос генерируется🔎")
                imagined = imagine(message.text, user_info[0][4], user_info[0][5])
                if imagined[0] == 200:

                    image = fetch(imagined[1])
                    
                    con = psycopg2.connect(user="postgres",
                                password="fvLNfuOhMlEETiWBtYHGnmJhhwEmrPFq",
                                host="monorail.proxy.rlwy.net",
                                port="40307",
                                database="railway")
                    cur = con.cursor()

                    cur.execute("""UPDATE User_info
                                SET user_last_task = %s
                                WHERE user_id = %s
                                """, (imagined[1]["task_id"], str(message.from_user.id)))
                    cur.execute("""UPDATE User_info
                                SET user_last_prompt = %s
                                WHERE user_id = %s
                                """, (message.text, str(message.from_user.id)))

                    con.commit()
                    cur.close()
                    con.close()

                    creation_time = int(time.time())
                    big_keyboard = create_big_keyboard(imagined[1]["task_id"], creation_time, user_info[0][4], user_info[0][5])

                    bot.edit_message_text(f"Вот результат по запросу: {message.text}", message.chat.id, bot_message.message_id)
                    bot.send_photo(message.chat.id, image, reply_markup=big_keyboard)

                elif imagined[0] == 400:
                    bot.send_message(message.chat.id, " ❌ Вы ввели некорректный запрос")
                elif imagined[0] == 401:
                    bot.send_message(message.chat.id, " ❌ Проблема с API ключом, обратитесь в поддержку")
                elif imagined[0] == 402:
                    bot.send_message(message.chat.id, " ❌ Проблема с оплатой API, обратитесь в поддержку")
                elif imagined[0] == 500:
                    bot.send_message(message.chat.id, " ❌ Проблема на стороне сервера, оратитесь в поддержку")
                elif imagined[0] != 200:
                    bot.send_message(message.chat.id, " ❌ Кажется, что-то пошло не так")
                if message.from_user.id in currently_drawing:
                    currently_drawing.remove(message.from_user.id)
            else:
                bot.send_message(message.chat.id, "❌ У вас не хватает токенов, токены можно купить в магазине")
                currently_drawing.remove(message.from_user.id)
        else:
            bot.send_message(message.chat.id, "❌ Некорректный ввод промпта")
            if message.from_user.id in currently_drawing:
                currently_drawing.remove(message.from_user.id)



def give_tokens(message):
    try:
        info = message.text.split()
        print(message.text.split())
        con = psycopg2.connect(user="postgres",
                            password="fvLNfuOhMlEETiWBtYHGnmJhhwEmrPFq",
                            host="monorail.proxy.rlwy.net",
                            port="40307",
                            database="railway")
        cur = con.cursor()

        cur.execute("""UPDATE User_info
                        SET user_credits = user_credits + %s
                        WHERE user_id = %s
                        """, (int(info[1]), info[0]))

        con.commit()
        cur.close()
        con.close()
        bot.send_message(message.chat.id, f"Пользователю с id {info[0]} начислено {info[1]} токенов")
    except:
        print("Something went wrong with give_tokens")


def take_tokens(message):
    try:
        info = message.text.split()
        print(message.text.split())
        con = psycopg2.connect(user="postgres",
                            password="fvLNfuOhMlEETiWBtYHGnmJhhwEmrPFq",
                            host="monorail.proxy.rlwy.net",
                            port="40307",
                            database="railway")
        cur = con.cursor()

        cur.execute("""UPDATE User_info
                        SET user_credits = user_credits - %s
                        WHERE user_id = %s
                        """, (int(info[1]), info[0]))

        con.commit()
        cur.close()
        con.close()
        bot.send_message(message.chat.id, f"У пользователя с id {info[0]} списано {info[1]} токенов")
    except:
        print("Something went wrong with take_tokens")

def remove_from_drawing(message):
    User_to_remove = message.text
    if User_to_remove in currently_drawing:
        currently_drawing.remove(User_to_remove)
        bot.send_message(message.chat.id, f"Пользователь с id {User_to_remove} успешно удален из currently drawing")
    else:
        bot.send_message(message.chat.id, f"Пользователь с id {User_to_remove} не в currently drawing")

@bot.message_handler(commands=['give_credit'])
def give_credit(message):
    if message.from_user.id in gods:
        bot.send_message(message.chat.id, 'Пришли id и количество токенов необходимое для увеличения')
        bot.register_next_step_handler(message, give_tokens)

@bot.message_handler(commands=['take_credit'])
def take_credit(message):
    if message.from_user.id in gods:
        bot.send_message(message.chat.id, 'Пришли id и количество токенов необходимое для уменьшения')
        bot.register_next_step_handler(message, take_tokens)

@bot.message_handler(commands=['currently_drawing_change'])
def currently_drawing_change(message):
    if message.from_user.id in gods:
        bot.send_message(message.chat.id, 'Пришли id для исключения из списка')
        bot.register_next_step_handler(message, remove_from_drawing)

@bot.message_handler(commands=['start_clocks'])
def currently_drawing_change(message):
    global relax_generations_count
    if message.from_user.id in gods:
        bot.send_message(message.chat.id, 'Часы запущены')
        Start_time = False
        while not Start_time:
            current_time = f"{datetime.utcnow()}".split()[1].split(":")
            if (current_time[0] == "00" or current_time[0] == "0") and (current_time[1] == "00" or current_time[1] == "0") and int(float(current_time[2])) == 0:
                Start_time = True
                bot.send_message(message.chat.id, 'Нулевое время достигнуто')
            time.sleep(1)

        while Start_time:
            relax_generations_count = 0
            time.sleep(86400)

while True:
    try:
        bot.infinity_polling(timeout=60)
    except:
        print(Exception)
