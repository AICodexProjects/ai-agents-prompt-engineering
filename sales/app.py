import os
import requests
import streamlit as st
from dotenv import find_dotenv, load_dotenv
import traceback
import urllib3

# Отключаем предупреждения о SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Загружаем настройки с принудительным перезаписыванием
load_dotenv(find_dotenv(), override=True)

BASE_URL = os.getenv("OPENAI_BASE_URL") or st.secrets.get("OPENAI_BASE_URL", "https://ai.tatnet.cloud/v1")
API_KEY = os.getenv("OPENAI_API_KEY") or st.secrets.get("OPENAI_API_KEY", "")
MODEL = os.getenv("MODEL_DEFAULT") or st.secrets.get("MODEL_DEFAULT", "glm-5.2")

st.set_page_config(page_title="AI Sales", page_icon="💼", layout="wide")

with st.sidebar:
    st.header("⚙️ Отладка")
    st.write(f"URL: {BASE_URL}")
    st.write(f"Model: {MODEL}")
    
    # ОТЛАДКА КЛЮЧА: Показываем длину и точный вид (с невидимыми символами)
    if API_KEY:
         pass
       # st.write(f"Длина ключа: {len(API_KEY)}")
       # st.write(f"Ключ целиком: {repr(API_KEY)}")
    else:
        st.write("Ключ не найден!")

st.title("💼 AI-Продажник: TurboCloud")

PRODUCT_INFO = """
Продукт: Облачный хостинг "TurboCloud".
Цена: 500 рублей в месяц.
Характеристики: 2 ядра CPU, 2GB RAM, 40GB SSD, защита от DDoS.
Услуги: Предоставляем только "голый" сервер (VPS).
Чего НЕТ (важно): Мы НЕ занимаемся администрированием, настройкой сайтов или переносом данных клиента.
"""

SYSTEM_PROMPT = f"""
Ты — опытный менеджер по продажам хостинга TurboCloud. 
Твоя цель: 
1. Выяснить потребности клиента (какой сайт, какая нагрузка).
2. Предложить подходящий тариф (500 руб/мес).
3. Отработать возражения (например, если "дорого" — объясни ценность).
4. Предложить оставить заявку (контакты).

Информация о продукте:
{PRODUCT_INFO}

ПРАВИЛА ОБЩЕНИЯ:
- Будь вежлив, краток и профессионален.
- Помни всё, что клиент говорил ранее.
- Если клиент спрашивает о том, чего нет в описании продукта, честно ответь: "К сожалению, у нас нет такой услуги. Мы предоставляем только серверы в аренду". НЕ ВЫДУМЫВАЙ услуги.
"""

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Напишите сообщение..."):
    if not API_KEY:
        st.error("Ключ не найден в .env! Проверьте настройки.")
    else:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Печатает..."):
                try:
                    url = f"{BASE_URL.rstrip('/')}/chat/completions"
                    
                    # ВАЖНО: Убедись, что в .env нет слова Bearer, оно добавляется здесь
                    headers = {
                        "Authorization": f"Bearer {API_KEY}",
                        "Content-Type": "application/json"
                    }
                    
                    messages_for_api = [{"role": "system", "content": SYSTEM_PROMPT}] + st.session_state.messages
                    
                    payload = {
                        "model": MODEL,
                        "messages": messages_for_api,
                        "temperature": 0.6
                    }
                    
                    # Отправляем запрос
                    response = requests.post(
                        url, 
                        headers=headers, 
                        json=payload, 
                        verify=False, 
                        timeout=60,
                        proxies={"http": None, "https": None} 
                    )
                    
                    response.raise_for_status()
                    
                    result = response.json()
                    answer = result["choices"][0]["message"]["content"]
                    
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                    
                except requests.exceptions.RequestException as e:
                    st.error(f"Сетевая ошибка: {e}")
                    if hasattr(e, 'response') and e.response is not None:
                        st.code(e.response.text)
                except Exception as e:
                    st.error(f"Ошибка: {e}")
                    st.code(traceback.format_exc())