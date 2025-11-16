# 🔑 Настройка OpenAI API

## Шаг 1: Добавьте API ключ в .env файл

Откройте файл `.env` и добавьте (или замените существующий):

```env
OPENAI_API_KEY=sk-your_openai_api_key_here
LLM_PROVIDER=openai
```

### ⚠️ Важно - Частые ошибки:

1. **NO пробелов** вокруг `=`
   - ❌ НЕПРАВИЛЬНО: `OPENAI_API_KEY = sk-xxx`
   - ✅ ПРАВИЛЬНО: `OPENAI_API_KEY=sk-xxx`

2. **Ключ должен начинаться с `sk-` или `sk-proj-`**
   - ✅ `sk-proj-xxxxxxxxxxxxx` (новый формат)
   - ✅ `sk-xxxxxxxxxxxxx` (старый формат)

3. **Замените placeholder на реальный ключ**
   - ❌ НЕПРАВИЛЬНО: `OPENAI_API_KEY=sk-your_openai_api_key_here`
   - ✅ ПРАВИЛЬНО: `OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxx`

4. **Проверьте, что скопировали полный ключ**
   - Ключ обычно длиной 50+ символов

5. **Используйте API ключ, не Organization ID**
   - API ключ начинается с `sk-`
   - Organization ID начинается по-другому

### Пример правильного .env:

```env
# Database
DATABASE_URL=sqlite:///./mastercard_chatbot.db

# OpenAI API
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxx
LLM_PROVIDER=openai

# Optional: Keep Groq as fallback
# GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxx
```

## Шаг 2: Перезапустите backend

1. Остановите текущий backend (Ctrl+C если запущен)
2. Запустите заново:
   ```powershell
   venv\Scripts\activate
   python main.py
   ```

Должно показать:
```
[OK] Initialized OpenAI LLM
```

## Шаг 3: Проверьте работу

После запуска backend попробуйте в чатботе:
- "hi" → должен ответить через OpenAI
- "What is ROI?" → должен ответить через OpenAI
- "Revenue for October 2024" → должен обработать БД-запрос

## Если хотите использовать Groq как основной (fallback на OpenAI)

Если хотите использовать Groq как основной провайдер, но иметь OpenAI как fallback:

```env
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxx
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxx
LLM_PROVIDER=groq
```

Система автоматически попробует Groq сначала, и если он не сработает - использует OpenAI.

## Проверка настройки

Запустите тест:
```powershell
venv\Scripts\python.exe test_groq_setup.py
```

Должно показать:
```
OPENAI_API_KEY: SET
Config OPENAI_API_KEY: SET
LLM initialized: YES
```

## Готово! 🎉

Теперь ваш чатбот использует OpenAI API для ответов на вопросы!

