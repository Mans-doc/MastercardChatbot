# 🌟 Универсальный чатбот

## Что изменилось

Чатбот теперь может отвечать на **любые вопросы**, не только на запросы о транзакциях!

### Как это работает

1. **Определение типа запроса:**
   - Чатбот автоматически определяет, это запрос к базе данных или общий вопрос
   - Если в запросе есть ключевые слова о транзакциях/бизнесе → обрабатывается как БД-запрос
   - Если нет → обрабатывается как общий вопрос через LLM

2. **Обработка БД-запросов:**
   - Парсинг запроса → генерация SQL → выполнение → форматирование
   - Результаты улучшаются через LLM для более естественных ответов

3. **Обработка общих вопросов:**
   - Прямой ответ через LLM (OpenAI GPT)
   - Специализация на бизнес и финансовых темах
   - Может отвечать на любые вопросы

## Требования

### Для общих вопросов (любые вопросы)

**Обязательно:** Нужен OpenAI API ключ

1. Получите API ключ: https://platform.openai.com/api-keys
2. Откройте файл `.env`
3. Добавьте или обновите:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```
4. Перезапустите backend

### Для БД-запросов

Работает **без** OpenAI API ключа (но ответы будут менее естественными)

## Примеры использования

### БД-запросы (работают всегда)

```
✅ "Revenue for October 2024"
✅ "Top 5 merchants by revenue"
✅ "Total transactions in Kazakhstan"
✅ "Decline rate for CID 12345"
```

### Общие вопросы (нужен OpenAI API key)

```
✅ "What is ROI?"
✅ "How to calculate break-even point?"
✅ "Explain cash flow statement"
✅ "What is the capital of Kazakhstan?"
✅ "Tell me a joke"
✅ "What is 1+1?"
✅ "Explain machine learning"
```

### Бизнес-вопросы (с акцентом на бизнес)

```
✅ "What is business analytics?"
✅ "How to improve sales?"
✅ "What is customer retention?"
✅ "Explain financial ratios"
```

## Логика работы

```python
1. Пользователь задает вопрос
   ↓
2. Определение типа запроса
   ├─ БД-запрос? → SQL обработка
   └─ Общий вопрос? → LLM обработка
   ↓
3. Ответ пользователю
```

### Ключевые слова для БД-запросов

Запросы с этими словами обрабатываются как БД-запросы:
- `transaction`, `revenue`, `merchant`, `decline`, `rejection`
- `kazakhstan`, `country`, `cid`
- `q1`, `q2`, `q3`, `q4`, месяцы
- `last year`, `this year`, `last month`, `this month`
- `top merchants`, `sales`, `amount`, `total`, `count`, `average`

## Настройка

### Включить/выключить общие вопросы

1. **Включить:** Добавьте `OPENAI_API_KEY` в `.env`
2. **Выключить:** Удалите `OPENAI_API_KEY` из `.env`

### Изменить специализацию

Отредактируйте файл `services.py`, метод `_handle_general_query()`:

```python
prompt = f"""You are a helpful AI assistant specializing in [ВАША_СПЕЦИАЛИЗАЦИЯ]...
```

## Примечания

- **Без OpenAI API:** Чатбот может отвечать только на БД-запросы
- **С OpenAI API:** Чатбот может отвечать на любые вопросы
- **Бизнес-фокус:** Встроен в промпт для лучших ответов на бизнес-вопросы
- **Естественность:** Все ответы улучшаются через LLM (если доступен)

## Тестирование

### Тест БД-запроса
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "Revenue for October 2024"}'
```

### Тест общего вопроса
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What is ROI?"}'
```

### Тест бизнес-вопроса
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "How to calculate break-even point?"}'
```

## Готово! 🎉

Теперь ваш чатбот может отвечать на **любые вопросы**, как настоящий GPT, с акцентом на бизнес-аналитику!

