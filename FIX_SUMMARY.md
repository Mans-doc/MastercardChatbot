# Исправление проблемы с одинаковыми ответами на разные запросы

## Проблема
Разные запросы определялись как один и тот же интент (чаще всего `decline_rate`), что приводило к одинаковым ответам.

## Решение

### 1. Улучшены паттерны для специфичных интентов
- Добавлены более специфичные паттерны для `average_transaction`, `transaction_status`, `transactions_by_currency`, `total_transactions`
- Улучшены паттерны для `decline_rate` (сделаны более специфичными)

### 2. Изменены приоритеты интентов
- Более специфичные интенты теперь проверяются первыми
- `total_transactions` проверяется раньше `transactions_by_merchant` и `decline_rate`
- `average_transaction`, `transaction_status`, `transactions_by_currency` имеют приоритет над `decline_rate`

### 3. Добавлена валидация интентов
- Для каждого интента добавлена проверка ключевых слов
- Если ключевые слова отсутствуют, score обнуляется или снижается
- Это предотвращает ложные срабатывания

### 4. Объединение паттернов
- Улучшенные паттерны из `improved_patterns.py` теперь объединяются с базовыми, а не заменяют их
- Это гарантирует, что все базовые паттерны всегда доступны

## Результаты

### ✅ Исправлено:
- "Average transaction amount in October" → `average_transaction` ✅
- "Transaction status breakdown" → `transaction_status` ✅
- "Transactions in USD" → `transactions_by_currency` ✅

### ⚠️ Требует доработки:
- "Total transactions in Kazakhstan" → все еще определяется как `transactions_by_merchant`
  - Причина: паттерны в `improved_patterns.py` могут перекрывать базовые
  - Решение: очистить или улучшить `improved_patterns.py`

## Рекомендации

1. **Очистить `improved_patterns.py`** от слишком широких паттернов:
   - Удалить `r"\btotal\b"` из `total_transactions` (слишком широкий)
   - Удалить `r"\brevenue\b"` из `total_transactions` (не относится к подсчету)
   - Удалить `r"\bcountries\b"` из `total_transactions` (не относится к подсчету)

2. **Запустить обучение модели** после очистки:
   ```bash
   python train_model.py
   ```

3. **Протестировать все запросы** после изменений

