"""
NLP Engine for parsing natural language and generating SQL queries.
"""
import re
import json
from typing import Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
from config import settings

# Optional spaCy import (может вызывать конфликты с Pydantic v2)
try:
    import spacy
    SPACY_AVAILABLE = True
except (ImportError, TypeError):
    # Если spaCy недоступен или вызывает конфликты - работаем без него
    SPACY_AVAILABLE = False
    spacy = None


def adapt_sql_for_db(sql: str, db_type: str = "sqlite") -> str:
    """Адаптировать SQL запрос для конкретной БД."""
    if db_type == "sqlite":
        # Заменяем PostgreSQL-специфичные функции на SQLite
        sql = re.sub(r'EXTRACT\(YEAR FROM (\w+)\)', r"CAST(strftime('%Y', \1) AS INTEGER)", sql)
        sql = re.sub(r'EXTRACT\(MONTH FROM (\w+)\)', r"CAST(strftime('%m', \1) AS INTEGER)", sql)
        sql = re.sub(r'ILIKE', 'LIKE', sql, flags=re.IGNORECASE)
        sql = re.sub(r'::NUMERIC', '', sql)
        # NULLIF можно оставить, SQLite поддерживает с версии 3.13.0
    return sql


class NLPEngine:
    """Natural Language Processing engine for intent recognition and entity extraction."""
    
    def _load_patterns(self) -> Dict[str, list]:
        """Загружает паттерны, пытаясь сначала загрузить улучшенные из файла."""
        # Базовые паттерны
        base_patterns = {
            "total_transactions": [
                r"total.*transaction",
                r"count.*transaction",
                r"how many.*transaction",
                r"number.*transaction",
                r"total.*number.*transaction",
                r"how.*many.*transaction",
                r"count.*of.*transaction"
            ],
            "revenue": [
                r"revenue",
                r"sales",
                r"total.*amount",
                r"total.*revenue"
            ],
            "decline_rate": [
                r"decline.*rate",
                r"rejection.*rate",
                r"failed.*transaction",
                r"what.*decline.*rate",
                r"show.*decline.*rate",
                r"calculate.*decline.*rate"
            ],
            "top_merchants": [
                r"top.*merchant",
                r"best.*merchant",
                r"leading.*merchant"
            ],
            "by_country": [
                r"in.*kazakhstan",
                r"in.*country",
                r"by.*country"
            ],
            "by_time": [
                r"in.*q1.*2024",
                r"in.*october",
                r"last.*year",
                r"last.*month"
            ],
            "by_cid": [
                r"cid.*\d+",
                r"card.*\d+"
            ],
            "average_transaction": [
                r"average.*transaction",
                r"avg.*transaction",
                r"mean.*transaction",
                r"average.*amount",
                r"avg.*amount",
                r"average.*transaction.*amount",
                r"avg.*transaction.*amount",
                r"mean.*transaction.*amount",
                r"what.*average.*transaction",
                r"what.*avg.*transaction"
            ],
            "transaction_status": [
                r"approved.*transaction",
                r"declined.*transaction",
                r"status.*transaction",
                r"successful.*transaction",
                r"failed.*transaction",
                r"transaction.*status",
                r"status.*breakdown",
                r"transaction.*status.*breakdown",
                r"show.*status",
                r"status.*distribution"
            ],
            "transactions_by_currency": [
                r"transaction.*currency",
                r"currency.*transaction",
                r"usd.*transaction",
                r"eur.*transaction",
                r"transactions.*usd",
                r"transactions.*eur",
                r"transactions.*in.*usd",
                r"transactions.*in.*eur",
                r"transactions.*in.*currency",
                r"show.*usd.*transaction",
                r"show.*eur.*transaction"
            ],
            "transactions_by_merchant": [
                r"transaction.*merchant",
                r"merchant.*transaction",
                r"all.*transaction.*merchant",
                r"merchant.*all.*transaction"
            ],
            "top_countries": [
                r"top.*country",
                r"top.*countries",
                r"countries.*revenue",
                r"countries.*by.*revenue",
                r"top.*country.*revenue",
                r"best.*country",
                r"leading.*country"
            ],
            "daily_statistics": [
                r"daily.*stat",
                r"per.*day",
                r"transaction.*day",
                r"daily.*transaction",
                r"daily.*revenue"
            ],
            "monthly_statistics": [
                r"monthly.*stat",
                r"per.*month",
                r"transaction.*month",
                r"monthly.*transaction",
                r"monthly.*revenue",
                r"monthly.*comparison"
            ],
            "merchant_statistics": [
                r"merchant.*stat",
                r"stat.*merchant",
                r"merchant.*info",
                r"merchant.*details"
            ],
            "comparison": [
                r"compare",
                r"comparison",
                r"vs",
                r"versus",
                r"between"
            ]
        }
        
        # Пытаемся загрузить улучшенные паттерны из файла и объединить с базовыми
        try:
            import os
            if os.path.exists('improved_patterns.py'):
                import importlib.util
                spec = importlib.util.spec_from_file_location("improved_patterns", "improved_patterns.py")
                improved = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(improved)
                if hasattr(improved, 'IMPROVED_INTENT_PATTERNS'):
                    print("[OK] Загружены улучшенные паттерны из improved_patterns.py")
                    # Объединяем улучшенные паттерны с базовыми (не заменяем!)
                    merged_patterns = base_patterns.copy()
                    for intent, patterns in improved.IMPROVED_INTENT_PATTERNS.items():
                        if intent in merged_patterns:
                            # Объединяем паттерны, убирая дубликаты
                            existing = set(merged_patterns[intent])
                            new_patterns = [p for p in patterns if p not in existing]
                            merged_patterns[intent].extend(new_patterns)
                        else:
                            # Добавляем новый интент
                            merged_patterns[intent] = patterns
                    return merged_patterns
        except Exception as e:
            print(f"[INFO] Не удалось загрузить улучшенные паттерны: {e}")
            print("      Используются базовые паттерны")
        
        return base_patterns
    
    def __init__(self):
        """Initialize NLP engine with multiple LLM providers (OpenAI, Groq, Gemini, HuggingFace)."""
        self.llm = None
        self.llm_provider = settings.llm_provider.lower()
        
        # Initialize intent patterns (always needed for query parsing)
        # Можно загрузить улучшенные паттерны из файла, если он существует
        self.intent_patterns = self._load_patterns()
        
        # Load spaCy model (optional - может вызывать конфликты с Pydantic v2)
        self.nlp = None
        if SPACY_AVAILABLE:
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except (OSError, Exception) as e:
                # spaCy not available - not critical
                self.nlp = None
        
        # Try to initialize LLM based on provider preference
        if self.llm_provider == "groq" and settings.groq_api_key:
            try:
                from langchain_groq import ChatGroq
                self.llm = ChatGroq(
                    model="llama-3.2-90b-text-preview",  # Latest stable model - free and fast!
                    temperature=0.7,
                    api_key=settings.groq_api_key
                )
                print("[OK] Initialized Groq LLM (free & fast!)")
            except Exception as e:
                print(f"Warning: Could not initialize Groq: {e}")
                self._try_fallback_providers()
        
        elif self.llm_provider == "gemini" and settings.google_api_key:
            try:
                from langchain_google_genai import ChatGoogleGenerativeAI
                self.llm = ChatGoogleGenerativeAI(
                    model="gemini-pro",
                    temperature=0.7,
                    google_api_key=settings.google_api_key
                )
                print("[OK] Initialized Google Gemini LLM (free!)")
            except Exception as e:
                print(f"Warning: Could not initialize Gemini: {e}")
                self._try_fallback_providers()
        
        elif self.llm_provider == "openai" and settings.openai_api_key:
            try:
                from langchain_openai import ChatOpenAI
                self.llm = ChatOpenAI(
                    model="gpt-3.5-turbo",
                    temperature=0.7,
                    api_key=settings.openai_api_key
                )
                print("[OK] Initialized OpenAI LLM")
            except Exception as e:
                print(f"Warning: Could not initialize OpenAI: {e}")
                self._try_fallback_providers()
        
        elif self.llm_provider == "huggingface" and settings.huggingface_api_key:
            try:
                # Hugging Face requires transformers, skip if not available
                from langchain_huggingface import ChatHuggingFace
                self.llm = ChatHuggingFace(
                    model_id="mistralai/Mistral-7B-Instruct-v0.1",
                    huggingfacehub_api_token=settings.huggingface_api_key,
                    temperature=0.7
                )
                print("[OK] Initialized Hugging Face LLM (free!)")
            except Exception as e:
                print(f"Warning: Could not initialize Hugging Face: {e}")
                print("   Note: Hugging Face requires transformers library")
                self._try_fallback_providers()
        else:
            # Try fallback providers
            self._try_fallback_providers()
    
    def _try_fallback_providers(self):
        """Try to initialize fallback LLM providers."""
        if self.llm is not None:
            return
        
        # Try Groq
        if settings.groq_api_key:
            try:
                from langchain_groq import ChatGroq
                self.llm = ChatGroq(
                    model="llama-3.1-70b-versatile",
                    temperature=0.7,
                    api_key=settings.groq_api_key
                )
                print("[OK] Initialized Groq LLM (fallback)")
                return
            except Exception:
                pass
        
        # Try Gemini
        if settings.google_api_key:
            try:
                from langchain_google_genai import ChatGoogleGenerativeAI
                self.llm = ChatGoogleGenerativeAI(
                    model="gemini-pro",
                    temperature=0.7,
                    google_api_key=settings.google_api_key
                )
                print("[OK] Initialized Google Gemini LLM (fallback)")
                return
            except Exception:
                pass
        
        # Try OpenAI
        if settings.openai_api_key:
            try:
                from langchain_openai import ChatOpenAI
                self.llm = ChatOpenAI(
                    model="gpt-3.5-turbo",
                    temperature=0.7,
                    api_key=settings.openai_api_key
                )
                print("[OK] Initialized OpenAI LLM (fallback)")
                return
            except Exception:
                pass
        
        # Try Hugging Face (requires transformers - skip if not available)
        if settings.huggingface_api_key:
            try:
                from langchain_huggingface import ChatHuggingFace
                self.llm = ChatHuggingFace(
                    model_id="mistralai/Mistral-7B-Instruct-v0.1",
                    huggingfacehub_api_token=settings.huggingface_api_key,
                    temperature=0.7
                )
                print("[OK] Initialized Hugging Face LLM (fallback)")
                return
            except Exception:
                pass
        
        if self.llm is None:
            print("[WARNING] No LLM provider configured. General questions won't work.")
            print("   Please configure one of: GROQ_API_KEY, GOOGLE_API_KEY, OPENAI_API_KEY, or HUGGINGFACE_API_KEY")
    
    def parse_query(self, query: str, use_llm_fallback: bool = True) -> Tuple[str, Dict[str, Any]]:
        """
        Parse user query to extract intent and entities using spaCy.
        
        Args:
            query: Natural language query
            use_llm_fallback: Если True, использует LLM для запросов, которые не распознаны spaCy
        
        Returns:
            Tuple of (intent, entities)
        """
        query_lower = query.lower()
        
        # Extract entities using spaCy
        entities = self._extract_entities(query)
        
        # Detect intent using spaCy (передаем оригинальный query для проверки)
        intent = self._detect_intent(query_lower, entities, original_query=query)
        
        # Если не распознано и LLM доступен, используем его как fallback
        if intent == "unknown" and use_llm_fallback and self.llm:
            llm_result = self._llm_parse(query)
            if llm_result:
                intent = llm_result.get("intent", "unknown")
                llm_entities = llm_result.get("entities", {})
                # Объединяем entities (LLM может найти то, что пропустил spaCy)
                entities.update(llm_entities)
        
        return intent, entities
    
    def _extract_entities(self, query: str) -> Dict[str, Any]:
        """Extract entities from query using spaCy NLP."""
        entities = {}
        
        # Используем spaCy для обработки запроса
        if self.nlp:
            doc = self.nlp(query)
            query_lower = query.lower()
            
            # Extract CID через spaCy (ищем "cid" + число)
            for i, token in enumerate(doc):
                if token.text.lower() == "cid" and i + 1 < len(doc):
                    next_token = doc[i + 1]
                    if next_token.like_num or next_token.text.isdigit():
                        entities["cid"] = next_token.text
                        break
            
            # Extract country через Named Entity Recognition (NER)
            countries = ["kazakhstan", "russia", "usa", "uk", "germany", "france", "united states", "united kingdom"]
            for ent in doc.ents:
                if ent.label_ in ["GPE", "LOC"]:  # Geographic/Location entities
                    country_lower = ent.text.lower()
                    # Проверяем точное совпадение или частичное
                    for country in countries:
                        if country in country_lower or country_lower in country:
                            entities["country"] = ent.text.title()
                            break
                    if "country" in entities:
                        break
            
            # Если не нашли через NER, проверяем простым поиском
            if "country" not in entities:
                for country in countries:
                    if country in query_lower:
                        entities["country"] = country.title()
                        break
            
            # Extract time period через DATE entities и анализ токенов
            time_keywords = {
                "q1": "q1_2024",
                "q2": "q2_2024",
                "q3": "q3_2024",
                "q4": "q4_2024",
                "october": "october",
                "january": "january",
                "february": "february",
                "march": "march",
                "april": "april",
                "may": "may",
                "june": "june",
                "july": "july",
                "august": "august",
                "september": "september",
                "november": "november",
                "december": "december"
            }
            
            # Проверяем DATE entities от spaCy
            for ent in doc.ents:
                if ent.label_ == "DATE":
                    date_text = ent.text.lower()
                    # Проверяем на кварталы
                    if "q1" in date_text or "first quarter" in date_text:
                        entities["time_period"] = "q1_2024"
                        break
                    elif "q2" in date_text or "second quarter" in date_text:
                        entities["time_period"] = "q2_2024"
                        break
                    elif "q3" in date_text or "third quarter" in date_text:
                        entities["time_period"] = "q3_2024"
                        break
                    elif "q4" in date_text or "fourth quarter" in date_text:
                        entities["time_period"] = "q4_2024"
                        break
                    # Проверяем на месяцы
                    for month_key, period in time_keywords.items():
                        if month_key in date_text:
                            entities["time_period"] = period
                            break
                    if "time_period" in entities:
                        break
            
            # Проверяем относительные даты через анализ токенов
            if "time_period" not in entities:
                query_tokens = [token.text.lower() for token in doc]
                if "last" in query_tokens and "year" in query_tokens:
                    entities["time_period"] = "last_year"
                elif "last" in query_tokens and "month" in query_tokens:
                    entities["time_period"] = "last_month"
                elif "this" in query_tokens and "year" in query_tokens:
                    entities["time_period"] = "this_year"
                elif "this" in query_tokens and "month" in query_tokens:
                    entities["time_period"] = "this_month"
                else:
                    # Проверяем месяцы напрямую
                    for month_key, period in time_keywords.items():
                        if month_key in query_lower:
                            entities["time_period"] = period
                            break
                    # Проверяем кварталы
                    if "q1" in query_lower and "2024" in query_lower:
                        entities["time_period"] = "q1_2024"
                    elif "q2" in query_lower and "2024" in query_lower:
                        entities["time_period"] = "q2_2024"
                    elif "q3" in query_lower and "2024" in query_lower:
                        entities["time_period"] = "q3_2024"
                    elif "q4" in query_lower and "2024" in query_lower:
                        entities["time_period"] = "q4_2024"
            
            # Extract merchant name через NER (ORG entities) и dependency parsing
            # Исключаем слова, которые не являются мерчантами (revenue, country, etc.)
            excluded_words = ["revenue", "country", "countries", "currency", "status", "transaction", 
                            "transactions", "amount", "rate", "statistics", "stat", "comparison"]
            
            for ent in doc.ents:
                if ent.label_ == "ORG":
                    ent_lower = ent.text.lower()
                    # Пропускаем, если это не мерчант
                    if any(word in ent_lower for word in excluded_words):
                        continue
                    # Проверяем, не является ли это известным мерчантом
                    if "s1lk" in ent_lower or "silk" in ent_lower:
                        entities["merchant_name"] = "S1lk Pay"
                    else:
                        entities["merchant_name"] = ent.text
                    break
            
            # Если не нашли через NER, используем dependency parsing
            if "merchant_name" not in entities:
                for token in doc:
                    if token.text.lower() in ["merchant", "for"]:
                        # Ищем объект предлога или зависимое слово
                        for child in token.children:
                            if child.dep_ in ["pobj", "dobj", "nmod", "compound"]:
                                if child.pos_ in ["PROPN", "NOUN"]:
                                    merchant_text = child.text
                                    # Проверяем, не является ли это исключенным словом
                                    if merchant_text.lower() in excluded_words:
                                        continue
                                    # Собираем составные имена
                                    for compound_child in child.children:
                                        if compound_child.dep_ == "compound":
                                            merchant_text = f"{compound_child.text} {merchant_text}"
                                    entities["merchant_name"] = merchant_text
                                    break
                        if "merchant_name" in entities:
                            break
            
            # Extract number for "top N" через spaCy
            for i, token in enumerate(doc):
                if token.text.lower() == "top" and i + 1 < len(doc):
                    next_token = doc[i + 1]
                    if next_token.like_num:
                        entities["top_n"] = int(next_token.text)
                        break
            
            # Проверяем известных мерчантов
            if "s1lk pay" in query_lower or "silk pay" in query_lower:
                entities["merchant_name"] = "S1lk Pay"
            
            # Extract currency через spaCy
            currencies = ["usd", "eur", "kzt", "rub", "gbp", "dollar", "euro", "tenge", "ruble", "pound"]
            for token in doc:
                token_lower = token.text.lower()
                if token_lower in currencies:
                    # Маппинг названий валют на коды
                    currency_map = {
                        "dollar": "USD", "usd": "USD",
                        "euro": "EUR", "eur": "EUR",
                        "tenge": "KZT", "kzt": "KZT",
                        "ruble": "RUB", "rub": "RUB",
                        "pound": "GBP", "gbp": "GBP"
                    }
                    entities["currency"] = currency_map.get(token_lower, token_lower.upper())
                    break
        
        else:
            # Fallback: простой поиск без spaCy (если spaCy не доступен)
            query_lower = query.lower()
            
            # Extract CID (простой поиск)
            if "cid" in query_lower:
                words = query_lower.split()
                for i, word in enumerate(words):
                    if word == "cid" and i + 1 < len(words):
                        next_word = words[i + 1]
                        if next_word.isdigit():
                            entities["cid"] = next_word
                            break
            
            # Extract country
            countries = ["kazakhstan", "russia", "usa", "uk", "germany", "france"]
            for country in countries:
                if country in query_lower:
                    entities["country"] = country.title()
                    break
            
            # Extract time period
            if "q1" in query_lower and "2024" in query_lower:
                entities["time_period"] = "q1_2024"
            elif "q2" in query_lower and "2024" in query_lower:
                entities["time_period"] = "q2_2024"
            elif "q3" in query_lower and "2024" in query_lower:
                entities["time_period"] = "q3_2024"
            elif "q4" in query_lower and "2024" in query_lower:
                entities["time_period"] = "q4_2024"
            elif "october" in query_lower:
                entities["time_period"] = "october"
            elif "last year" in query_lower:
                entities["time_period"] = "last_year"
            elif "last month" in query_lower:
                entities["time_period"] = "last_month"
            elif "this year" in query_lower:
                entities["time_period"] = "this_year"
            elif "this month" in query_lower:
                entities["time_period"] = "this_month"
            
            # Extract merchant name (fallback)
            # Исключаем слова, которые не являются мерчантами
            excluded_words = ["revenue", "country", "countries", "currency", "status", "transaction", 
                            "transactions", "amount", "rate", "statistics", "stat", "comparison"]
            
            # Проверяем известных мерчантов
            if "s1lk pay" in query_lower or "silk pay" in query_lower:
                entities["merchant_name"] = "S1lk Pay"
            # Ищем "for" или "merchant" только если это не исключенное слово
            elif "for" in query_lower:
                words = query_lower.split()
                for i, word in enumerate(words):
                    if word == "for" and i + 1 < len(words):
                        next_word = words[i + 1]
                        if next_word.lower() not in excluded_words:
                            # Проверяем, не является ли это известным мерчантом
                            if "s1lk" in next_word.lower() or "silk" in next_word.lower():
                                entities["merchant_name"] = "S1lk Pay"
                            else:
                                entities["merchant_name"] = next_word.title()
                            break
            
            # Extract top N
            if "top" in query_lower:
                words = query_lower.split()
                for i, word in enumerate(words):
                    if word == "top" and i + 1 < len(words):
                        next_word = words[i + 1]
                        if next_word.isdigit():
                            entities["top_n"] = int(next_word)
                            break
            
            # Extract currency (fallback)
            currencies = ["usd", "eur", "kzt", "rub", "gbp"]
            currency_map = {
                "dollar": "USD", "usd": "USD",
                "euro": "EUR", "eur": "EUR",
                "tenge": "KZT", "kzt": "KZT",
                "ruble": "RUB", "rub": "RUB",
                "pound": "GBP", "gbp": "GBP"
            }
            for currency_key, currency_code in currency_map.items():
                if currency_key in query_lower:
                    entities["currency"] = currency_code
                    break
        
        return entities
    
    def _detect_intent(self, query: str, entities: Dict[str, Any], original_query: str = None) -> str:
        """Detect intent from query using spaCy."""
        if original_query is None:
            original_query = query
        intent_scores = {}
        
        if self.nlp:
            # Используем spaCy для анализа запроса
            doc = self.nlp(query.lower())
            
            # Получаем лемматизированные токены для лучшего сопоставления
            query_lemmas = [token.lemma_ for token in doc]
            query_text = " ".join(query_lemmas)
            query_tokens = [token.text.lower() for token in doc]
            
            # Анализируем каждый интент
            for intent, patterns in self.intent_patterns.items():
                score = 0
                for pattern in patterns:
                    # Сначала проверяем через regex (точное совпадение)
                    import re
                    if re.search(pattern, query.lower(), re.IGNORECASE):
                        score += 3  # Regex совпадение дает высокий приоритет
                    
                    # Очищаем паттерн от regex символов для поиска
                    pattern_clean = pattern.replace(r".*", " ").replace(r"\b", "").replace(r"\\", "").strip()
                    pattern_words = pattern_clean.split()
                    
                    # Проверяем через лемматизацию
                    for pattern_word in pattern_words:
                        pattern_word_clean = pattern_word.lower().strip()
                        if pattern_word_clean:
                            # Ищем в лемматизированном тексте
                            if pattern_word_clean in query_text:
                                score += 2  # Лемматизация дает больше веса
                            # Ищем в оригинальных токенах
                            elif pattern_word_clean in query_tokens:
                                score += 1
                            # Проверяем через токены spaCy
                            for token in doc:
                                if token.lemma_ == pattern_word_clean or token.text.lower() == pattern_word_clean:
                                    score += 1
                                    break
                    
                    # Также проверяем полный паттерн (упрощенный)
                    if pattern_clean.lower() in query.lower():
                        score += 1
                
                # Специальная логика для повышения приоритета специфичных интентов
                if intent == "top_countries":
                    if "top" in query_tokens and ("country" in query_tokens or "countries" in query_tokens):
                        score += 10  # Значительное повышение приоритета
                elif intent == "average_transaction":
                    # Проверяем, что запрос действительно про average, а не просто содержит слово "amount"
                    if "average" in query_tokens or "avg" in query_tokens or "mean" in query_tokens:
                        score += 5
                    else:
                        score = 0  # Если нет слова average/avg/mean, это не average_transaction
                elif intent == "transaction_status":
                    # Проверяем, что запрос действительно про status
                    if "status" in query_tokens or "breakdown" in query_tokens:
                        score += 5
                    else:
                        score = 0  # Если нет слова status/breakdown, это не transaction_status
                elif intent == "transactions_by_currency":
                    # Проверяем, что запрос действительно про валюту
                    if any(curr in query_tokens for curr in ["usd", "eur", "currency", "dollar", "euro"]):
                        score += 5
                    else:
                        score = 0  # Если нет упоминания валюты, это не transactions_by_currency
                elif intent == "total_transactions":
                    # Проверяем, что запрос действительно про подсчет транзакций
                    if ("total" in query_tokens and "transaction" in query_tokens) or \
                       ("count" in query_tokens and "transaction" in query_tokens) or \
                       ("how" in query_tokens and "many" in query_tokens) or \
                       ("number" in query_tokens and "transaction" in query_tokens):
                        score += 10  # Высокий приоритет для явных запросов на подсчет
                    else:
                        # Если нет явного упоминания total/count/how many/number, обнуляем
                        score = 0
                
                if score > 0:
                    intent_scores[intent] = score
        else:
            # Fallback: простой поиск без spaCy
            query_lower = query.lower()
            query_words = query_lower.split()
            import re
            for intent, patterns in self.intent_patterns.items():
                score = 0
                for pattern in patterns:
                    # Сначала проверяем через regex (точное совпадение)
                    if re.search(pattern, query_lower, re.IGNORECASE):
                        score += 3  # Regex совпадение дает высокий приоритет
                    
                    # Простой поиск ключевых слов
                    pattern_clean = pattern.replace(r".*", " ").replace(r"\b", "").replace(r"\\", "").strip()
                    if pattern_clean.lower() in query_lower:
                        score += 1
                
                # Специальная логика для повышения приоритета специфичных интентов (fallback)
                if intent == "top_countries":
                    if "top" in query_words and ("country" in query_words or "countries" in query_words):
                        score += 10
                elif intent == "average_transaction":
                    if "average" in query_words or "avg" in query_words or "mean" in query_words:
                        score += 5
                    else:
                        score = 0
                elif intent == "transaction_status":
                    if "status" in query_words or "breakdown" in query_words:
                        score += 5
                    else:
                        score = 0
                elif intent == "transactions_by_currency":
                    if any(curr in query_words for curr in ["usd", "eur", "currency", "dollar", "euro"]):
                        score += 5
                    else:
                        score = 0
                elif intent == "total_transactions":
                    if ("total" in query_words and "transaction" in query_words) or \
                       ("count" in query_words and "transaction" in query_words) or \
                       ("how" in query_words and "many" in query_words) or \
                       ("number" in query_words and "transaction" in query_words):
                        score += 10  # Высокий приоритет для явных запросов на подсчет
                    else:
                        score = 0
                
                if score > 0:
                    intent_scores[intent] = score
        
        # Determine primary intent
        if intent_scores:
            primary_intent = max(intent_scores, key=intent_scores.get)
            
            # Combine intents if needed (приоритетная обработка)
            # Приоритет: специфичные интенты обрабатываются первыми
            # Более специфичные интенты имеют приоритет над общими
            if "top_countries" in intent_scores:
                return "top_countries"
            elif "revenue" in intent_scores and "top_merchants" in intent_scores:
                return "top_merchants_by_revenue"
            elif "total_transactions" in intent_scores and "by_cid" in entities:
                return "transactions_by_cid"
            elif "total_transactions" in intent_scores:
                # total_transactions имеет приоритет над другими интентами
                # Проверяем явные ключевые слова для total_transactions
                query_words_check = original_query.lower().split()
                query_lower_check = original_query.lower()
                # Явная проверка ключевых слов
                if ("total" in query_words_check and "transaction" in query_words_check) or \
                   ("count" in query_words_check and "transaction" in query_words_check) or \
                   ("how" in query_words_check and "many" in query_words_check) or \
                   ("number" in query_words_check and "transaction" in query_words_check) or \
                   ("total" in query_lower_check and "transaction" in query_lower_check):
                    return "total_transactions"
                # Если score для total_transactions достаточно высокий, используем его
                elif intent_scores.get("total_transactions", 0) > 0:
                    return "total_transactions"
                else:
                    return "total_transactions"
            elif "average_transaction" in intent_scores:
                # average_transaction имеет приоритет над decline_rate
                return "average_transaction"
            elif "transaction_status" in intent_scores:
                # transaction_status имеет приоритет над decline_rate
                return "transaction_status"
            elif "transactions_by_currency" in intent_scores:
                # transactions_by_currency имеет приоритет над decline_rate
                return "transactions_by_currency"
            elif "transactions_by_merchant" in intent_scores:
                return "transactions_by_merchant"
            elif "decline_rate" in intent_scores:
                # decline_rate проверяется последним, так как его паттерны могут быть слишком широкими
                return "decline_rate"
            elif "daily_statistics" in intent_scores:
                return "daily_statistics"
            elif "monthly_statistics" in intent_scores:
                return "monthly_statistics"
            elif "merchant_statistics" in intent_scores:
                return "merchant_statistics"
            elif "comparison" in intent_scores:
                return "comparison"
            elif "total_transactions" in intent_scores:
                return "total_transactions"
            elif "revenue" in intent_scores:
                return "revenue"
            
            return primary_intent
        
        return "unknown"
    
    def _llm_parse(self, query: str) -> Optional[Dict[str, Any]]:
        """Use LLM to parse query (if available)."""
        if not self.llm:
            return None
        
        prompt = f"""Parse the following query about transaction data and extract:
1. Intent (one of: total_transactions, revenue, decline_rate, top_merchants_by_revenue, transactions_by_cid, average_transaction, transaction_status, transactions_by_currency, transactions_by_merchant, top_countries, daily_statistics, monthly_statistics, merchant_statistics, comparison)
2. Entities (JSON format with: cid, country, time_period, merchant_name, top_n, currency)

Query: {query}

Return JSON format:
{{"intent": "...", "entities": {{"key": "value"}}}}
"""
        
        try:
            from langchain_core.messages import HumanMessage
            messages = [HumanMessage(content=prompt)]
            response = self.llm.invoke(messages)
            if hasattr(response, 'content'):
                try:
                    result = json.loads(response.content)
                    return result
                except json.JSONDecodeError:
                    # Try to extract JSON from response
                    json_match = re.search(r'\{.*\}', response.content, re.DOTALL)
                    if json_match:
                        result = json.loads(json_match.group())
                        return result
        except Exception as e:
            print(f"LLM parsing error: {e}")
        
        return None
    
    def generate_sql(self, intent: str, entities: Dict[str, Any]) -> str:
        """
        Generate SQL query from intent and entities.
        
        Args:
            intent: Detected intent
            entities: Extracted entities
            
        Returns:
            SQL query string
        """
        time_filter = self._get_time_filter(entities.get("time_period"))
        country_filter = f"AND country = '{entities['country']}'" if entities.get("country") else ""
        cid_filter = f"AND cid = '{entities['cid']}'" if entities.get("cid") else ""
        # Используем LIKE для совместимости с SQLite
        merchant_name = entities.get("merchant_name", "").replace("'", "''")
        merchant_filter = f"AND LOWER(merchant_name) LIKE LOWER('%{merchant_name}%')" if entities.get("merchant_name") else ""
        
        if intent == "total_transactions":
            sql = f"""
                SELECT COUNT(*) as total_transactions
                FROM transactions
                WHERE 1=1
                {time_filter}
                {country_filter}
                {merchant_filter}
            """
        
        elif intent == "transactions_by_cid":
            sql = f"""
                SELECT 
                    COUNT(*) as total_transactions,
                    SUM(CASE WHEN status = 'approved' THEN 1 ELSE 0 END) as approved,
                    SUM(CASE WHEN status = 'declined' THEN 1 ELSE 0 END) as declined,
                    SUM(amount) as total_amount
                FROM transactions
                WHERE 1=1
                {cid_filter}
                {time_filter}
            """
        
        elif intent == "decline_rate":
            # SQLite совместимая версия
            sql = f"""
                SELECT 
                    COUNT(*) as total_transactions,
                    SUM(CASE WHEN status = 'declined' THEN 1 ELSE 0 END) as declined_transactions,
                    ROUND(
                        CAST(SUM(CASE WHEN status = 'declined' THEN 1 ELSE 0 END) AS REAL) / 
                        NULLIF(COUNT(*), 0) * 100, 2
                    ) as decline_rate_percent
                FROM transactions
                WHERE 1=1
                {cid_filter}
                {time_filter}
                {merchant_filter}
            """
        
        elif intent == "top_merchants_by_revenue":
            top_n = entities.get("top_n", 5)
            sql = f"""
                SELECT 
                    merchant_id,
                    merchant_name,
                    country,
                    COUNT(*) as transaction_count,
                    SUM(amount) as total_revenue,
                    ROUND(AVG(amount), 2) as avg_transaction_amount
                FROM transactions
                WHERE status = 'approved'
                    {time_filter}
                    {country_filter}
                GROUP BY merchant_id, merchant_name, country
                ORDER BY total_revenue DESC
                LIMIT {top_n}
            """
        
        elif intent == "revenue":
            sql = f"""
                SELECT 
                    SUM(amount) as total_revenue,
                    COUNT(*) as transaction_count,
                    ROUND(AVG(amount), 2) as avg_transaction_amount
                FROM transactions
                WHERE status = 'approved'
                    {time_filter}
                    {country_filter}
                    {merchant_filter}
            """
        
        elif intent == "average_transaction":
            sql = f"""
                SELECT 
                    ROUND(AVG(amount), 2) as avg_transaction_amount,
                    MIN(amount) as min_transaction_amount,
                    MAX(amount) as max_transaction_amount,
                    COUNT(*) as total_transactions
                FROM transactions
                WHERE 1=1
                    {time_filter}
                    {country_filter}
                    {merchant_filter}
                    {cid_filter}
            """
        
        elif intent == "transaction_status":
            sql = f"""
                SELECT 
                    status,
                    COUNT(*) as count,
                    SUM(amount) as total_amount,
                    ROUND(
                        CAST(COUNT(*) AS REAL) * 100.0 / 
                        NULLIF((SELECT COUNT(*) FROM transactions WHERE 1=1 {time_filter} {country_filter} {merchant_filter}), 0), 
                        2
                    ) as percentage
                FROM transactions
                WHERE 1=1
                    {time_filter}
                    {country_filter}
                    {merchant_filter}
                GROUP BY status
                ORDER BY count DESC
            """
        
        elif intent == "transactions_by_currency":
            currency = entities.get("currency", "")
            currency_filter = f"AND currency = '{currency}'" if currency else ""
            sql = f"""
                SELECT 
                    currency,
                    COUNT(*) as transaction_count,
                    SUM(amount) as total_amount,
                    ROUND(AVG(amount), 2) as avg_amount,
                    SUM(CASE WHEN status = 'approved' THEN 1 ELSE 0 END) as approved_count
                FROM transactions
                WHERE 1=1
                    {time_filter}
                    {country_filter}
                    {currency_filter}
                GROUP BY currency
                ORDER BY total_amount DESC
            """
        
        elif intent == "transactions_by_merchant":
            sql = f"""
                SELECT 
                    merchant_id,
                    merchant_name,
                    country,
                    COUNT(*) as transaction_count,
                    SUM(amount) as total_revenue,
                    SUM(CASE WHEN status = 'approved' THEN 1 ELSE 0 END) as approved_count,
                    SUM(CASE WHEN status = 'declined' THEN 1 ELSE 0 END) as declined_count,
                    ROUND(AVG(amount), 2) as avg_transaction_amount
                FROM transactions
                WHERE 1=1
                    {time_filter}
                    {country_filter}
                    {merchant_filter}
                GROUP BY merchant_id, merchant_name, country
                ORDER BY transaction_count DESC
            """
        
        elif intent == "top_countries":
            top_n = entities.get("top_n", 5)
            sql = f"""
                SELECT 
                    country,
                    COUNT(*) as transaction_count,
                    SUM(amount) as total_revenue,
                    ROUND(AVG(amount), 2) as avg_transaction_amount,
                    SUM(CASE WHEN status = 'approved' THEN 1 ELSE 0 END) as approved_count
                FROM transactions
                WHERE 1=1
                    {time_filter}
                GROUP BY country
                ORDER BY total_revenue DESC
                LIMIT {top_n}
            """
        
        elif intent == "daily_statistics":
            db_type = "sqlite" if settings.database_url.startswith("sqlite") else "postgresql"
            if db_type == "sqlite":
                sql = f"""
                    SELECT 
                        DATE(transaction_date) as date,
                        COUNT(*) as transaction_count,
                        SUM(amount) as daily_revenue,
                        SUM(CASE WHEN status = 'approved' THEN 1 ELSE 0 END) as approved_count,
                        SUM(CASE WHEN status = 'declined' THEN 1 ELSE 0 END) as declined_count
                    FROM transactions
                    WHERE 1=1
                        {time_filter}
                        {country_filter}
                    GROUP BY DATE(transaction_date)
                    ORDER BY date DESC
                    LIMIT 30
                """
            else:
                sql = f"""
                    SELECT 
                        DATE(transaction_date) as date,
                        COUNT(*) as transaction_count,
                        SUM(amount) as daily_revenue,
                        SUM(CASE WHEN status = 'approved' THEN 1 ELSE 0 END) as approved_count,
                        SUM(CASE WHEN status = 'declined' THEN 1 ELSE 0 END) as declined_count
                    FROM transactions
                    WHERE 1=1
                        {time_filter}
                        {country_filter}
                    GROUP BY DATE(transaction_date)
                    ORDER BY date DESC
                    LIMIT 30
                """
        
        elif intent == "monthly_statistics":
            db_type = "sqlite" if settings.database_url.startswith("sqlite") else "postgresql"
            if db_type == "sqlite":
                sql = f"""
                    SELECT 
                        CAST(strftime('%Y', transaction_date) AS INTEGER) as year,
                        CAST(strftime('%m', transaction_date) AS INTEGER) as month,
                        COUNT(*) as transaction_count,
                        SUM(amount) as monthly_revenue,
                        ROUND(AVG(amount), 2) as avg_transaction_amount,
                        SUM(CASE WHEN status = 'approved' THEN 1 ELSE 0 END) as approved_count
                    FROM transactions
                    WHERE 1=1
                        {country_filter}
                    GROUP BY year, month
                    ORDER BY year DESC, month DESC
                    LIMIT 12
                """
            else:
                sql = f"""
                    SELECT 
                        EXTRACT(YEAR FROM transaction_date) as year,
                        EXTRACT(MONTH FROM transaction_date) as month,
                        COUNT(*) as transaction_count,
                        SUM(amount) as monthly_revenue,
                        ROUND(AVG(amount), 2) as avg_transaction_amount,
                        SUM(CASE WHEN status = 'approved' THEN 1 ELSE 0 END) as approved_count
                    FROM transactions
                    WHERE 1=1
                        {country_filter}
                    GROUP BY year, month
                    ORDER BY year DESC, month DESC
                    LIMIT 12
                """
        
        elif intent == "merchant_statistics":
            sql = f"""
                SELECT 
                    m.merchant_name,
                    m.country,
                    m.category,
                    COUNT(t.id) as total_transactions,
                    SUM(t.amount) as total_revenue,
                    ROUND(AVG(t.amount), 2) as avg_transaction_amount,
                    SUM(CASE WHEN t.status = 'approved' THEN 1 ELSE 0 END) as approved_transactions
                FROM merchants m
                LEFT JOIN transactions t ON m.merchant_id = t.merchant_id
                WHERE 1=1
                    {time_filter}
                    {country_filter}
                GROUP BY m.merchant_id, m.merchant_name, m.country, m.category
                ORDER BY total_revenue DESC
            """
        
        elif intent == "comparison":
            # Для сравнения используем базовый запрос с группировкой по периодам
            sql = f"""
                SELECT 
                    COUNT(*) as total_transactions,
                    SUM(amount) as total_revenue,
                    ROUND(AVG(amount), 2) as avg_transaction_amount
                FROM transactions
                WHERE 1=1
                    {country_filter}
                    {merchant_filter}
            """
        
        else:
            # Default query
            sql = """
                SELECT 
                    COUNT(*) as total_transactions,
                    SUM(amount) as total_revenue
                FROM transactions
                WHERE 1=1
            """
        
        return sql.strip()
    
    def _get_time_filter(self, time_period: Optional[str]) -> str:
        """Generate SQL time filter from time period entity."""
        if not time_period:
            return ""
        
        now = datetime.now()
        
        if time_period == "q1_2024":
            return "AND transaction_date >= '2024-01-01' AND transaction_date < '2024-04-01'"
        elif time_period == "q2_2024":
            return "AND transaction_date >= '2024-04-01' AND transaction_date < '2024-07-01'"
        elif time_period == "q3_2024":
            return "AND transaction_date >= '2024-07-01' AND transaction_date < '2024-10-01'"
        elif time_period == "q4_2024":
            return "AND transaction_date >= '2024-10-01' AND transaction_date < '2025-01-01'"
        elif time_period == "october":
            # SQLite совместимая версия
            db_type = "sqlite" if settings.database_url.startswith("sqlite") else "postgresql"
            if db_type == "sqlite":
                return "AND CAST(strftime('%m', transaction_date) AS INTEGER) = 10"
            else:
                return "AND EXTRACT(MONTH FROM transaction_date) = 10"
        elif time_period == "last_year":
            one_year_ago = now - timedelta(days=365)
            return f"AND transaction_date >= '{one_year_ago.strftime('%Y-%m-%d')}'"
        elif time_period == "last_month":
            one_month_ago = now - timedelta(days=30)
            return f"AND transaction_date >= '{one_month_ago.strftime('%Y-%m-%d')}'"
        elif time_period == "this_year":
            db_type = "sqlite" if settings.database_url.startswith("sqlite") else "postgresql"
            if db_type == "sqlite":
                return f"AND CAST(strftime('%Y', transaction_date) AS INTEGER) = {now.year}"
            else:
                return f"AND EXTRACT(YEAR FROM transaction_date) = {now.year}"
        elif time_period == "this_month":
            db_type = "sqlite" if settings.database_url.startswith("sqlite") else "postgresql"
            if db_type == "sqlite":
                return f"AND CAST(strftime('%Y', transaction_date) AS INTEGER) = {now.year} AND CAST(strftime('%m', transaction_date) AS INTEGER) = {now.month}"
            else:
                return f"AND EXTRACT(YEAR FROM transaction_date) = {now.year} AND EXTRACT(MONTH FROM transaction_date) = {now.month}"
        
        return ""

