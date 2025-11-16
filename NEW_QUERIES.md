# 🆕 Новые типы запросов

## Добавленные возможности

Чатбот теперь поддерживает **10 новых типов запросов** в дополнение к существующим!

## 📋 Новые типы запросов

### 1. Average Transaction (Средний размер транзакции)
**Примеры:**
- "Average transaction amount in October"
- "What is the average transaction value?"
- "Mean transaction amount for last month"

**Что возвращает:**
- Средний размер транзакции
- Минимальный размер
- Максимальный размер
- Общее количество транзакций

---

### 2. Transaction Status (Статистика по статусам)
**Примеры:**
- "Transaction status breakdown for last month"
- "Show me approved and declined transactions"
- "How many successful transactions?"

**Что возвращает:**
- Количество approved/declined транзакций
- Процентное соотношение
- Общая сумма по статусам

---

### 3. Transactions by Currency (Транзакции по валюте)
**Примеры:**
- "Transactions in USD"
- "Show me EUR transactions"
- "Transactions by currency"

**Что возвращает:**
- Статистика по каждой валюте
- Количество транзакций
- Общая сумма
- Количество approved

---

### 4. Transactions by Merchant (Все транзакции мерчанта)
**Примеры:**
- "All transactions for S1lk Pay"
- "Show me all merchant transactions"
- "Transactions by merchant"

**Что возвращает:**
- Полная статистика по каждому мерчанту
- Количество транзакций
- Revenue
- Approved/Declined счетчики

---

### 5. Top Countries (Топ стран)
**Примеры:**
- "Top 10 countries by revenue"
- "Top countries by transactions"
- "Best performing countries"

**Что возвращает:**
- Топ N стран по revenue
- Количество транзакций
- Средний размер транзакции
- Количество approved

---

### 6. Daily Statistics (Дневная статистика)
**Примеры:**
- "Daily statistics for last 30 days"
- "Show me daily revenue"
- "Transactions per day"

**Что возвращает:**
- Статистика по дням (до 30 дней)
- Дневной revenue
- Количество транзакций в день
- Approved/Declined по дням

---

### 7. Monthly Statistics (Месячная статистика)
**Примеры:**
- "Monthly revenue comparison"
- "Show me monthly statistics"
- "Revenue per month"

**Что возвращает:**
- Статистика по месяцам (до 12 месяцев)
- Месячный revenue
- Средний размер транзакции
- Количество транзакций

---

### 8. Merchant Statistics (Статистика мерчантов)
**Примеры:**
- "Merchant statistics for Kazakhstan"
- "Show me merchant details"
- "Merchant information"

**Что возвращает:**
- Полная информация о мерчантах
- Категории мерчантов
- Статистика транзакций
- Revenue по мерчантам

---

### 9. Comparison (Сравнение)
**Примеры:**
- "Compare revenue between Q1 and Q2"
- "Compare transactions"
- "Show me comparison"

**Что возвращает:**
- Сравнительная статистика
- Общие метрики для сравнения

---

## 📊 Визуализация

Каждый тип запроса имеет свою визуализацию:

- **Bar Charts**: top_merchants, top_countries, transactions_by_currency, monthly_statistics
- **Pie Charts**: transaction_status, decline_rate
- **Line Charts**: daily_statistics

## 🎯 Примеры использования

### Базовые запросы (существующие)
1. "Total transactions for S1lk Pay in Q1 2024"
2. "Top 5 merchants by revenue in Kazakhstan last year"
3. "Decline rate for CID 12345 in October"
4. "Revenue for October 2024"

### Новые запросы
5. "Average transaction amount in October"
6. "Transaction status breakdown for last month"
7. "Top 10 countries by revenue"
8. "Daily statistics for last 30 days"
9. "Monthly revenue comparison"
10. "All transactions for S1lk Pay"
11. "Transactions in USD"
12. "Merchant statistics for Kazakhstan"

## 🔍 Комбинации фильтров

Все новые запросы поддерживают фильтры:
- **По времени**: "Average transaction in October 2024"
- **По стране**: "Top countries in Kazakhstan"
- **По мерчанту**: "Daily statistics for S1lk Pay"
- **По валюте**: "Transactions in USD for last month"

## 💡 Советы

1. **Используйте конкретные периоды**: "last month", "Q1 2024", "October"
2. **Указывайте количество для топов**: "Top 10 countries"
3. **Комбинируйте фильтры**: "Average transaction in Kazakhstan for October"
4. **Используйте синонимы**: "avg", "mean", "average" - все работают

## 🚀 Что дальше?

После добавления новых запросов:
1. Протестируйте каждый тип запроса
2. Запустите обучение: `python train_model.py`
3. Проверьте визуализации
4. Соберите обратную связь от пользователей

## 📈 Статистика

Теперь чатбот поддерживает:
- **5 базовых** типов запросов
- **10 новых** типов запросов
- **Итого: 15+** различных типов запросов!

Все запросы работают с фильтрами по времени, стране, мерчанту, валюте и CID.

