"""
Скрипт для обучения и улучшения NLP модели на основе исторических данных.
Анализирует chat_logs и улучшает паттерны распознавания интентов.
"""
import json
import re
from collections import defaultdict, Counter
from sqlalchemy.orm import Session
from database import SessionLocal
from models import ChatLog
from typing import Dict, List, Tuple
import pandas as pd


class ModelTrainer:
    """Класс для обучения и улучшения NLP модели."""
    
    def __init__(self):
        """Инициализация тренера."""
        self.db = SessionLocal()
    
    def analyze_chat_logs(self, days: int = 30, min_occurrences: int = 2) -> Dict:
        """
        Анализирует исторические данные из chat_logs.
        
        Args:
            days: Количество дней для анализа
            min_occurrences: Минимальное количество вхождений для паттерна
        
        Returns:
            Словарь с анализом
        """
        from datetime import datetime, timedelta
        
        since = datetime.now() - timedelta(days=days)
        logs = self.db.query(ChatLog).filter(
            ChatLog.created_at >= since,
            ChatLog.success == True
        ).all()
        
        print(f"📊 Анализирую {len(logs)} успешных запросов за последние {days} дней...")
        
        # Группировка по интентам
        intent_queries = defaultdict(list)
        intent_patterns = defaultdict(Counter)
        
        for log in logs:
            if log.intent and log.user_query:
                intent_queries[log.intent].append(log.user_query.lower())
                
                # Извлекаем ключевые слова из успешных запросов
                words = re.findall(r'\b\w+\b', log.user_query.lower())
                for word in words:
                    if len(word) > 3:  # Игнорируем короткие слова
                        intent_patterns[log.intent][word] += 1
        
        # Анализ неуспешных запросов
        failed_logs = self.db.query(ChatLog).filter(
            ChatLog.created_at >= since,
            ChatLog.success == False
        ).all()
        
        failed_queries = [log.user_query for log in failed_logs if log.user_query]
        
        return {
            'total_logs': len(logs),
            'successful_logs': len(logs),
            'failed_logs': len(failed_logs),
            'intent_queries': dict(intent_queries),
            'intent_patterns': {k: dict(v.most_common(20)) for k, v in intent_patterns.items()},
            'failed_queries': failed_queries[:50],  # Первые 50 неуспешных
            'intent_distribution': Counter([log.intent for log in logs if log.intent])
        }
    
    def generate_improved_patterns(self, analysis: Dict) -> Dict[str, List[str]]:
        """
        Генерирует улучшенные паттерны на основе анализа.
        
        Args:
            analysis: Результат analyze_chat_logs
        
        Returns:
            Словарь с улучшенными паттернами для каждого интента
        """
        improved_patterns = {}
        
        for intent, queries in analysis['intent_patterns'].items():
            patterns = []
            
            # Базовые паттерны из текущей реализации
            base_patterns = {
                'total_transactions': [
                    r"total.*transaction", r"count.*transaction", r"how many.*transaction",
                    r"number.*transaction", r"amount.*transaction"
                ],
                'revenue': [
                    r"revenue", r"sales", r"total.*amount", r"total.*revenue",
                    r"income", r"earnings"
                ],
                'decline_rate': [
                    r"decline.*rate", r"rejection.*rate", r"failed.*transaction",
                    r"declined", r"rejected"
                ],
                'top_merchants': [
                    r"top.*merchant", r"best.*merchant", r"leading.*merchant",
                    r"highest.*merchant", r"top.*seller"
                ],
            }
            
            # Добавляем базовые паттерны
            if intent in base_patterns:
                patterns.extend(base_patterns[intent])
            
            # Добавляем новые паттерны на основе частых слов
            top_words = list(queries.keys())[:10]
            for word in top_words:
                if queries[word] >= 2:  # Минимум 2 вхождения
                    patterns.append(rf"\b{word}\b")
            
            improved_patterns[intent] = list(set(patterns))  # Убираем дубликаты
        
        return improved_patterns
    
    def suggest_new_patterns(self, analysis: Dict) -> List[Dict]:
        """
        Предлагает новые паттерны на основе неуспешных запросов.
        
        Args:
            analysis: Результат analyze_chat_logs
        
        Returns:
            Список предложений для новых паттернов
        """
        suggestions = []
        
        # Анализируем неуспешные запросы
        for query in analysis['failed_queries']:
            query_lower = query.lower()
            
            # Пытаемся определить, что пользователь хотел
            if any(word in query_lower for word in ['show', 'display', 'list', 'get']):
                if any(word in query_lower for word in ['transaction', 'data', 'info']):
                    suggestions.append({
                        'query': query,
                        'suggested_intent': 'total_transactions',
                        'reason': 'Содержит слова запроса данных о транзакциях'
                    })
            
            if any(word in query_lower for word in ['profit', 'earn', 'money']):
                suggestions.append({
                    'query': query,
                    'suggested_intent': 'revenue',
                    'reason': 'Содержит слова, связанные с доходом'
                })
        
        return suggestions[:20]  # Первые 20 предложений
    
    def export_training_data(self, output_file: str = 'training_data.json'):
        """
        Экспортирует данные для обучения в JSON.
        
        Args:
            output_file: Имя файла для экспорта
        """
        analysis = self.analyze_chat_logs()
        
        training_data = {
            'intent_examples': {},
            'statistics': {
                'total_queries': analysis['total_logs'],
                'success_rate': analysis['successful_logs'] / max(analysis['total_logs'], 1) * 100,
                'intent_distribution': dict(analysis['intent_distribution'])
            }
        }
        
        # Экспортируем примеры для каждого интента
        for intent, queries in analysis['intent_queries'].items():
            training_data['intent_examples'][intent] = queries[:50]  # Первые 50 примеров
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(training_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Данные для обучения экспортированы в {output_file}")
        return training_data
    
    def print_analysis_report(self):
        """Выводит отчет об анализе."""
        analysis = self.analyze_chat_logs()
        
        print("\n" + "="*60)
        print("📊 ОТЧЕТ ОБ АНАЛИЗЕ МОДЕЛИ")
        print("="*60)
        
        print(f"\n📈 Статистика:")
        print(f"  • Всего запросов: {analysis['total_logs']}")
        print(f"  • Успешных: {analysis['successful_logs']}")
        print(f"  • Неуспешных: {analysis['failed_logs']}")
        if analysis['total_logs'] > 0:
            success_rate = analysis['successful_logs'] / analysis['total_logs'] * 100
            print(f"  • Успешность: {success_rate:.1f}%")
        
        print(f"\n🎯 Распределение по интентам:")
        for intent, count in analysis['intent_distribution'].most_common():
            print(f"  • {intent}: {count} запросов")
        
        print(f"\n🔍 Топ ключевые слова по интентам:")
        for intent, patterns in analysis['intent_patterns'].items():
            if patterns:
                top_words = list(patterns.items())[:5]
                print(f"  • {intent}: {', '.join([f'{w}({c})' for w, c in top_words])}")
        
        if analysis['failed_queries']:
            print(f"\n❌ Примеры неуспешных запросов (первые 5):")
            for query in analysis['failed_queries'][:5]:
                print(f"  • {query}")
        
        # Предложения по улучшению
        suggestions = self.suggest_new_patterns(analysis)
        if suggestions:
            print(f"\n💡 Предложения по улучшению (первые 5):")
            for sug in suggestions[:5]:
                print(f"  • Запрос: '{sug['query']}'")
                print(f"    → Предлагаемый интент: {sug['suggested_intent']}")
                print(f"    → Причина: {sug['reason']}")
        
        print("\n" + "="*60)
    
    def update_nlp_patterns(self, output_file: str = 'improved_patterns.py'):
        """
        Генерирует улучшенные паттерны для nlp_engine.py.
        
        Args:
            output_file: Имя файла для сохранения паттернов
        """
        analysis = self.analyze_chat_logs()
        improved_patterns = self.generate_improved_patterns(analysis)
        
        # Генерируем Python код
        code = "# Автоматически сгенерированные улучшенные паттерны\n"
        code += "# Используйте эти паттерны в nlp_engine.py\n\n"
        code += "IMPROVED_INTENT_PATTERNS = {\n"
        
        for intent, patterns in improved_patterns.items():
            code += f'    "{intent}": [\n'
            for pattern in patterns:
                code += f'        r"{pattern}",\n'
            code += "    ],\n"
        
        code += "}\n"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(code)
        
        print(f"✅ Улучшенные паттерны сохранены в {output_file}")
        print("💡 Паттерны автоматически загрузятся при следующем запуске приложения!")
        print("   Просто перезапустите: python main.py")
    
    def close(self):
        """Закрывает соединение с БД."""
        self.db.close()


def main():
    """Основная функция для запуска обучения."""
    trainer = ModelTrainer()
    
    try:
        print("🚀 Запуск анализа и обучения модели...\n")
        
        # 1. Анализ данных
        trainer.print_analysis_report()
        
        # 2. Экспорт данных для обучения
        print("\n📤 Экспорт данных для обучения...")
        trainer.export_training_data('training_data.json')
        
        # 3. Генерация улучшенных паттернов
        print("\n🔧 Генерация улучшенных паттернов...")
        trainer.update_nlp_patterns('improved_patterns.py')
        
        print("\n✅ Обучение завершено!")
        print("\n📝 Следующие шаги:")
        print("  1. Перезапустите приложение: python main.py")
        print("  2. Паттерны загрузятся автоматически!")
        print("  3. Протестируйте улучшенную модель в Streamlit")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    finally:
        trainer.close()


if __name__ == "__main__":
    main()

