# 🆓 Бесплатные API для чатбота

## Рекомендуемые бесплатные альтернативы OpenAI

### 1. **Groq** (⭐ Рекомендуется - самый быстрый!)

**Почему Groq:**
- ✅ **Полностью бесплатный**
- ✅ **Очень быстрый** (до 500 tokens/sec!)
- ✅ **Хорошее качество** (Llama 3.1 70B)
- ✅ **Легкая настройка**
- ✅ **Большие лимиты**

**Как получить API ключ:**

1. Перейдите на: https://console.groq.com/
2. Зарегистрируйтесь (можно через Google/GitHub)
3. Перейдите в "API Keys" → "Create API Key"
4. Скопируйте ключ

**Настройка:**

Откройте файл `.env` и добавьте:
```env
GROQ_API_KEY=your_groq_api_key_here
LLM_PROVIDER=groq
```

---

### 2. **Google Gemini** (⭐ Альтернатива - хорошее качество)

**Почему Gemini:**
- ✅ **Бесплатный tier**
- ✅ **Отличное качество** (Gemini Pro)
- ✅ **Хорошая поддержка русского**
- ✅ **От Google**

**Как получить API ключ:**

1. Перейдите на: https://aistudio.google.com/app/apikey
2. Войдите через Google аккаунт
3. Нажмите "Create API Key"
4. Скопируйте ключ

**Настройка:**

Откройте файл `.env` и добавьте:
```env
GOOGLE_API_KEY=your_google_api_key_here
LLM_PROVIDER=gemini
```

---

### 3. **Hugging Face** (Опционально)

**Особенности:**
- ✅ **Бесплатный**
- ⚠️ **Медленнее** чем Groq/Gemini
- ✅ **Много моделей на выбор**

**Как получить API ключ:**

1. Перейдите на: https://huggingface.co/
2. Зарегистрируйтесь
3. Перейдите в Settings → Access Tokens
4. Создайте новый токен

**Настройка:**

Откройте файл `.env` и добавьте:
```env
HUGGINGFACE_API_KEY=your_hf_api_key_here
LLM_PROVIDER=huggingface
```

---

## Быстрая установка

### Шаг 1: Установите зависимости

```powershell
venv\Scripts\activate
pip install -r requirements.txt
```

### Шаг 2: Выберите провайдера

**Вариант A: Groq (рекомендуется)**
```env
GROQ_API_KEY=gsk_xxxxxxxxxxxxx
LLM_PROVIDER=groq
```

**Вариант B: Google Gemini**
```env
GOOGLE_API_KEY=AIzaSyxxxxxxxxxxxxx
LLM_PROVIDER=gemini
```

**Вариант C: Hugging Face**
```env
HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxxx
LLM_PROVIDER=huggingface
```

### Шаг 3: Перезапустите backend

```powershell
# Остановите текущий backend (Ctrl+C)
# Запустите заново
python main.py
```

---

## Приоритет провайдеров

Система автоматически использует провайдеров в следующем порядке (fallback):

1. **Указанный в LLM_PROVIDER** (из `.env`)
2. **Groq** (если есть `GROQ_API_KEY`)
3. **Gemini** (если есть `GOOGLE_API_KEY`)
4. **OpenAI** (если есть `OPENAI_API_KEY`)
5. **Hugging Face** (если есть `HUGGINGFACE_API_KEY`)

---

## Сравнение провайдеров

| Провайдер | Скорость | Качество | Лимиты | Русский язык |
|-----------|----------|----------|--------|--------------|
| **Groq** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Очень высокие | ⭐⭐⭐⭐ |
| **Gemini** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | Высокие | ⭐⭐⭐⭐⭐ |
| **Hugging Face** | ⭐⭐⭐ | ⭐⭐⭐ | Средние | ⭐⭐⭐ |
| **OpenAI** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | Платный | ⭐⭐⭐⭐⭐ |

---

## Рекомендация

**Используйте Groq** для начала:
- Самый быстрый
- Полностью бесплатный
- Легкая настройка
- Отличное качество для большинства задач

---

## Тестирование

После настройки попробуйте:

```bash
# Тест общего вопроса
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What is ROI?"}'
```

Или через веб-интерфейс: http://localhost:8501

---

## Проблемы?

### "No LLM provider configured"
- Проверьте, что добавили API ключ в `.env`
- Проверьте правильность ключа
- Перезапустите backend

### "Could not initialize Groq/Gemini"
- Проверьте интернет-соединение
- Убедитесь, что ключ правильный
- Проверьте лимиты API (обычно проблема в этом)

### Медленные ответы
- Используйте Groq (самый быстрый)
- Или Gemini (хороший баланс)

---

## Готово! 🎉

Теперь ваш чатбот может отвечать на **любые вопросы** совершенно **бесплатно**!

