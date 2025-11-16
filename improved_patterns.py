# Автоматически сгенерированные улучшенные паттерны
# Используйте эти паттерны в nlp_engine.py

IMPROVED_INTENT_PATTERNS = {
    "unknown": [
        r"\bhello\b",
    ],
    "revenue": [
        r"income",
        r"sales",
        r"revenue",
        r"total.*revenue",
        r"\brevenue\b",
        r"\b2024\b",
        r"\boctober\b",
        r"total.*amount",
        r"earnings",
    ],
    "total_transactions": [
        r"\btransaction\b",
        r"total.*transaction",
        r"\brevenue\b",
        r"how many.*transaction",
        r"\btotal\b",
        r"amount.*transaction",
        r"\bcountries\b",
        r"count.*transaction",
        r"\btransactions\b",
        r"number.*transaction",
    ],
    "general_question": [
    ],
    "decline_rate": [
        r"\bdecline\b",
        r"decline.*rate",
        r"\brate\b",
        r"\btransaction\b",
        r"\btotal\b",
        r"rejected",
        r"failed.*transaction",
        r"rejection.*rate",
        r"declined",
        r"\btransactions\b",
    ],
    "top_merchants_by_revenue": [
    ],
    "by_time": [
    ],
    "top_countries": [
        r"\bmerchants\b",
        r"\bmonthly\b",
        r"\brevenue\b",
        r"\bcomparison\b",
        r"\boctober\b",
        r"\bkazakhstan\b",
        r"\bcountries\b",
    ],
    "transactions_by_merchant": [
        r"\btotal\b",
        r"\btransactions\b",
    ],
    "daily_statistics": [
    ],
    "average_transaction": [
    ],
    "transaction_status": [
    ],
    "transactions_by_currency": [
    ],
}
