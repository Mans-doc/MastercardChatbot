"""
Тестовый скрипт для проверки работы spaCy в проекте.
"""
import sys
import os

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'

from nlp_engine import NLPEngine

def test_spacy():
    """Тестирует работу spaCy в NLP Engine."""
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ SPACY")
    print("=" * 60)
    
    # Инициализируем NLP Engine
    print("\n1. Инициализация NLP Engine...")
    try:
        nlp_engine = NLPEngine()
        print("   [OK] NLP Engine создан")
    except Exception as e:
        print(f"   [ERROR] Ошибка создания NLP Engine: {e}")
        return False
    
    # Проверяем, загружен ли spaCy
    print("\n2. Проверка загрузки spaCy...")
    if nlp_engine.nlp is not None:
        print("   [OK] spaCy модель загружена!")
        print(f"   Модель: {nlp_engine.nlp.meta.get('name', 'unknown')}")
        print(f"   Версия: {nlp_engine.nlp.meta.get('version', 'unknown')}")
    else:
        print("   [WARNING] spaCy модель НЕ загружена (используется fallback)")
        print("   Установите модель: python -m spacy download en_core_web_sm")
        return False
    
    # Тестируем извлечение сущностей
    print("\n3. Тестирование извлечения сущностей...")
    test_queries = [
        "revenue for october 2024",
        "top 5 merchants in kazakhstan",
        "decline rate for CID 12345",
        "total transactions for S1lk Pay in Q1 2024"
    ]
    
    for query in test_queries:
        print(f"\n   Запрос: '{query}'")
        intent, entities = nlp_engine.parse_query(query)
        print(f"      Intent: {intent}")
        if entities:
            print(f"      Entities: {entities}")
        else:
            print(f"      Entities: (пусто)")
    
    # Тестируем NER напрямую
    print("\n4. Тестирование Named Entity Recognition (NER)...")
    test_text = "revenue for october 2024 in kazakhstan"
    doc = nlp_engine.nlp(test_text)
    
    print(f"   Текст: '{test_text}'")
    print(f"   Найденные сущности:")
    for ent in doc.ents:
        print(f"      - {ent.text} ({ent.label_})")
    
    if not doc.ents:
        print("      (сущности не найдены)")
    
    # Тестируем лемматизацию
    print("\n5. Тестирование лемматизации...")
    test_words = ["transactions", "revenues", "merchants", "declined"]
    print("   Слова -> Леммы:")
    for word in test_words:
        doc_word = nlp_engine.nlp(word)
        if doc_word:
            lemma = doc_word[0].lemma_
            print(f"      {word} -> {lemma}")
    
    # Тестируем определение интента
    print("\n6. Тестирование определения интента...")
    intent_tests = [
        ("total transactions", "total_transactions"),
        ("revenue for october", "revenue"),
        ("decline rate", "decline_rate"),
        ("top 5 merchants", "top_merchants"),
    ]
    
    for query, expected_intent in intent_tests:
        intent, _ = nlp_engine.parse_query(query)
        status = "[OK]" if intent == expected_intent or expected_intent in intent else "[WARN]"
        print(f"   {status} '{query}' -> {intent} (ожидалось: {expected_intent})")
    
    print("\n" + "=" * 60)
    print("[OK] ТЕСТИРОВАНИЕ ЗАВЕРШЕНО")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    try:
        success = test_spacy()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n[ERROR] КРИТИЧЕСКАЯ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

