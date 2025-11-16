"""
Скрипт для тестирования различных запросов к чатботу
"""
import os
import sys
os.environ['PYTHONIOENCODING'] = 'utf-8'
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from services import ChatbotService
import json

def test_query(query: str):
    """Тестирует один запрос и выводит результаты"""
    print(f"\n{'='*60}")
    print(f"Запрос: {query}")
    print('='*60)
    
    service = ChatbotService()
    response = service.process_query(query)
    
    print(f"[OK] Intent: {response.intent}")
    print(f"[OK] Success: {response.success}")
    print(f"[OK] Execution time: {response.execution_time:.3f}s")
    
    if response.error_message:
        print(f"[ERROR] Error: {response.error_message}")
    
    if response.result_data:
        print(f"[OK] Results: {len(response.result_data)} rows")
        print(f"\nПервые 3 строки результатов:")
        for i, row in enumerate(response.result_data[:3], 1):
            print(f"  {i}. {row}")
    else:
        print("[WARNING] No result data")
    
    if response.response_text:
        print(f"\n[INFO] Response text (первые 200 символов):")
        print(f"   {response.response_text[:200]}...")
    
    if response.sql_query:
        print(f"\n[SQL] SQL Query:")
        print(f"   {response.sql_query[:150]}...")
    
    return response

if __name__ == "__main__":
    print("Тестирование различных запросов к чатботу\n")
    
    # Список тестовых запросов
    test_queries = [
        "Top 10 countries by revenue",
        "Average transaction amount in October",
        "Transaction status breakdown for last month",
        "Daily statistics for last 30 days",
        "Top 5 merchants by revenue in Kazakhstan",
        "Revenue for October 2024",
        "Total transactions in Kazakhstan",
        "Transactions in USD"
    ]
    
    results = []
    for query in test_queries:
        try:
            response = test_query(query)
            results.append({
                "query": query,
                "intent": response.intent,
                "success": response.success,
                "result_count": len(response.result_data) if response.result_data else 0
            })
        except Exception as e:
            print(f"❌ Ошибка при обработке запроса: {e}")
            results.append({
                "query": query,
                "intent": "error",
                "success": False,
                "result_count": 0
            })
    
    # Итоговая статистика
    print(f"\n{'='*60}")
    print("ИТОГОВАЯ СТАТИСТИКА")
    print('='*60)
    successful = sum(1 for r in results if r["success"])
    print(f"[OK] Успешных запросов: {successful}/{len(results)}")
    print(f"[FAIL] Неудачных запросов: {len(results) - successful}/{len(results)}")
    
    print(f"\nДетали по каждому запросу:")
    for r in results:
        status = "[OK]" if r["success"] else "[FAIL]"
        print(f"  {status} {r['query']} -> {r['intent']} ({r['result_count']} rows)")

