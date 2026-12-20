import os
import re
from fastapi import FastAPI, Request
import requests

app = FastAPI()

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL_NAME = "openai/gpt-oss-20b"

@app.post("/")
async def main(request: Request):
    body = await request.json()
    user_text = body["request"]["original_utterance"]

    print("KEY EXISTS:", bool(GROQ_API_KEY))

    try:
        response = requests.post(
            GROQ_API_URL,
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": MODEL_NAME,
                "messages": [
                    {
                        "role": "system",
                        "content": "Ты голосовой помощник. Отвечай кратко, по-русски, без маркдауна и списков. Максимум 2-3 предложения."
                    },
                    {"role": "user", "content": user_text},
                ],
                "max_tokens": 200,
                "temperature": 0.7,
            },
            timeout=4,
        )
    except Exception as e:
        print("REQUEST ERROR:", str(e))
        return {
            "version": body["version"],
            "session": body["session"],
            "response": {
                "end_session": False,
                "text": "Ошибка соединения с нейросетью.",
            },
        }

    if response.status_code != 200:
        print("GROQ ERROR:", response.status_code, response.text)
        return {
            "version": body["version"],
            "session": body["session"],
            "response": {
                "end_session": False,
                "text": "Нейросеть временно недоступна.",
            },
        }

    answer = response.json()["choices"][0]["message"]["content"]

    # Очистка от markdown и жёсткая обрезка до лимита Яндекса (1024 символа)
    answer = re.sub(r"[*#_`~]", "", answer).strip()
    if len(answer) > 1000:
        answer = answer[:1000] + "..."

    return {
        "version": body["version"],
        "session": body["session"],
        "response": {
            "end_session": False,
            "text": answer,
        },
    }
