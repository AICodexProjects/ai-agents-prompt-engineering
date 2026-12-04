import os
import requests
import streamlit as st
from dotenv import find_dotenv, load_dotenv
import traceback
import urllib3

# Отключаем предупреждения о SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Загружаем настройки с принудительной перезаписью
load_dotenv(find_dotenv(), override=True)

BASE_URL = os.getenv("OPENAI_BASE_URL") or st.secrets.get("OPENAI_BASE_URL", "https://ai.tatnet.cloud/v1")
API_KEY = os.getenv("OPENAI_API_KEY") or st.secrets.get("OPENAI_API_KEY", "")
MODEL = os.getenv("MODEL_DEFAULT") or st.secrets.get("MODEL_DEFAULT", "glm-5.2")

st.set_page_config(page_title="AI Recruiter", page_icon="🧐", layout="wide")

st.title("🧐 AI-Рекрутер: Оценка кандидата")

# Создаем две колонки для ввода
col1, col2 = st.columns(2)

with col1:
    st.subheader("Описание вакансии")
    vacancy = st.text_area("Вставьте требования к вакансии", height=300, placeholder="Требования: Python, опыт от 3 лет, знание Django...")

with col2:
    st.subheader("Резюме кандидата")
    resume = st.text_area("Вставьте текст резюме", height=300, placeholder="Иван, 25 лет. Опыт работы: 2 года...")

# Промпт для рекрутера (строгий и структурированный)
RECRUITER_PROMPT = """
Ты — профессиональный IT-рекрутер с большим опытом. Твоя задача — провести строгую и объективную оценку резюме кандидата на соответствие требованиям вакансии.

ВАЖНЕЙШЕЕ ПРАВИЛО: 
Не додумывай опыт кандидата! Опирайся ТОЛЬКО на текст резюме. Если в резюме не хватает информации (например, не указан стек технологий, опыт работы или образование), ты должен прямо написать "Не указано" и снизить балл за этот пункт.

Твоя оценка должна быть строго структурирована по следующему шаблону:

1. Оценка (от 0 до 10): [Только цифра]
2. Сильные стороны: [Краткий список того, что совпадает с вакансией]
3. Пробелы (чего не хватает): [Что требуется в вакансии, но отсутствует в резюме, или что не указано]
4. Подтверждающие факты: [Цитаты из резюме, подтверждающие опыт]
5. Итоговый вывод: [1-2 предложения: стоит ли звать на собеседование и почему]
"""

if st.button("Оценить кандидата", type="primary"):
    if not vacancy or not resume:
        st.warning("⚠️ Пожалуйста, заполните оба поля: и вакансию, и резюме.")
    else:
        with st.spinner("Анализируем резюме..."):
            try:
                url = f"{BASE_URL.rstrip('/')}/chat/completions"
                headers = {
                    "Authorization": f"Bearer {API_KEY}",
                    "Content-Type": "application/json"
                }
                
                # Формируем сообщение для API
                user_content = f"ВАКАНСИЯ:\n{vacancy}\n\nРЕЗЮМЕ КАНДИДАТА:\n{resume}"
                
                payload = {
                    "model": MODEL,
                    "messages": [
                        {"role": "system", "content": RECRUITER_PROMPT},
                        {"role": "user", "content": user_content}
                    ],
                    "temperature": 0.1 # Низкая температура для строгости и отсутствия креатива
                }
                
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
                
                st.success("Анализ завершен!")
                st.markdown("---")
                st.markdown(answer)
                
            except Exception as e:
                st.error(f"Произошла ошибка: {e}")
                if hasattr(e, 'response') and e.response is not None:
                    st.code(e.response.text)