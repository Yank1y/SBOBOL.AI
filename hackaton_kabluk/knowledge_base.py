import json
import sqlite3
from datetime import datetime
import random

class BankingKnowledgeBase:
    def __init__(self, db_name="banking_knowledge.db"):
        self.db_name = db_name
        self.create_tables()
        self.initialize_knowledge_base()
    
    def create_tables(self):
        """Создание таблиц базы знаний"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Таблица банков
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS banks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                market_share REAL,
                digital_score INTEGER,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица продуктов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bank_id INTEGER,
                product_type TEXT NOT NULL,
                product_name TEXT NOT NULL,
                interest_rate_min REAL,
                interest_rate_max REAL,
                term_min INTEGER,
                term_max INTEGER,
                amount_min REAL,
                amount_max REAL,
                features TEXT,
                requirements TEXT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (bank_id) REFERENCES banks (id)
            )
        ''')
        
        # Таблица анализа
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analysis_patterns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pattern_type TEXT NOT NULL,
                keywords TEXT NOT NULL,
                response_template TEXT NOT NULL,
                analysis_method TEXT NOT NULL,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица сравнений
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS comparisons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_type TEXT NOT NULL,
                parameter_name TEXT NOT NULL,
                parameter_value TEXT NOT NULL,
                bank_name TEXT NOT NULL,
                weight INTEGER DEFAULT 1,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица рекомендаций
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scenario TEXT NOT NULL,
                bank_name TEXT NOT NULL,
                recommendation_text TEXT NOT NULL,
                priority INTEGER DEFAULT 1,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def initialize_knowledge_base(self):
        """Инициализация базы знаний с данными"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Проверяем, есть ли уже данные
        cursor.execute("SELECT COUNT(*) FROM banks")
        if cursor.fetchone()[0] == 0:
            self._populate_initial_data(conn, cursor)
        
        conn.commit()
        conn.close()
    
    def _populate_initial_data(self, conn, cursor):
        """Заполнение начальными данными"""
        
        # Добавляем банки
        banks = [
            ('Сбербанк', 'государственный', 44.5, 95),
            ('ВТБ', 'государственный', 15.2, 85),
            ('Тинькофф', 'частный', 8.7, 98),
            ('Альфа-Банк', 'частный', 7.3, 90),
            ('Открытие', 'государственный', 5.1, 80),
            ('Газпромбанк', 'государственный', 4.8, 75),
            ('Райффайзенбанк', 'иностранный', 3.2, 88),
            ('Совкомбанк', 'частный', 2.9, 82)
        ]
        
        cursor.executemany('''
            INSERT INTO banks (name, type, market_share, digital_score)
            VALUES (?, ?, ?, ?)
        ''', banks)
        
        # Добавляем продукты (кредиты)
        products_data = [
            # Сбербанк
            (1, 'credit', 'Потребительский кредит', 11.9, 19.9, 3, 60, 50000, 5000000, 'Без залога, онлайн-оформление', 'Паспорт, справка о доходах'),
            (1, 'credit', 'Ипотека', 7.4, 15.2, 12, 360, 300000, 60000000, 'Льготные программы, господдержка', 'Паспорт, документы на недвижимость'),
            (1, 'credit', 'Автокредит', 8.9, 16.5, 12, 84, 100000, 5000000, 'Страхование КАСКО, trade-in', 'Паспорт, водительские права'),
            
            # ВТБ
            (2, 'credit', 'Потребительский кредит', 12.5, 20.1, 6, 84, 30000, 3000000, 'Льготы для госслужащих', 'Паспорт, справка 2-НДФЛ'),
            (2, 'credit', 'Ипотека', 7.8, 14.9, 12, 360, 500000, 50000000, 'Семейная ипотека', 'Паспорт, свидетельство о браке'),
            
            # Тинькофф
            (3, 'credit', 'Кредит наличными', 9.9, 21.9, 3, 36, 50000, 2000000, 'Онлайн-оформление за 5 минут', 'Паспорт, мобильное приложение'),
            (3, 'credit', 'Кредитная карта', 22.9, 29.9, 12, 60, 15000, 300000, 'Кэшбэк до 30%', 'Паспорт РФ'),
            
            # Альфа-Банк
            (4, 'credit', 'Потребительский кредит', 10.9, 18.5, 6, 60, 50000, 3000000, 'Премиальное обслуживание', 'Паспорт, подтверждение дохода'),
            (4, 'credit', 'Ипотека', 8.2, 15.8, 12, 300, 600000, 40000000, 'Для зарплатных клиентов', 'Паспорт, выписка по счету'),
        ]
        
        cursor.executemany('''
            INSERT INTO products (bank_id, product_type, product_name, interest_rate_min, 
            interest_rate_max, term_min, term_max, amount_min, amount_max, features, requirements)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', products_data)
        
        # Добавляем вклады
        deposits_data = [
            (1, 'deposit', 'Сохраняй', 6.2, 7.1, 3, 36, 10000, 10000000, 'Без пополнения и снятия', 'Паспорт'),
            (1, 'deposit', 'Пополняй', 5.8, 6.7, 6, 36, 10000, 5000000, 'Пополнение без ограничений', 'Паспорт'),
            (2, 'deposit', 'Доходный', 6.5, 7.3, 12, 36, 50000, 3000000, 'Ежемесячная капитализация', 'Паспорт'),
            (3, 'deposit', 'Тинькофф Вклад', 7.2, 8.1, 3, 24, 50000, 2000000, 'Онлайн-оформление', 'Паспорт, приложение'),
            (4, 'deposit', 'Альфа-Вклад', 6.8, 7.6, 6, 36, 100000, 5000000, 'Премиальные условия', 'Паспорт'),
        ]
        
        cursor.executemany('''
            INSERT INTO products (bank_id, product_type, product_name, interest_rate_min, 
            interest_rate_max, term_min, term_max, amount_min, amount_max, features, requirements)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', deposits_data)
        
        # Добавляем карты
        cards_data = [
            (1, 'card', 'Карта Халва', 0, 0, 0, 0, 0, 0, 'Рассрочка 0%, кэшбэк 1.5%', 'Паспорт'),
            (1, 'card', 'Сбербанк Premier', 15000, 15000, 12, 12, 0, 0, 'Премиальное обслуживание, персональный менеджер', 'Доход от 150к/мес'),
            (3, 'card', 'Tinkoff Platinum', 1890, 1890, 12, 12, 0, 0, 'Кэшбэк до 30%, страховки', 'Паспорт'),
            (3, 'card', 'Tinkoff Black', 99, 99, 12, 12, 0, 0, 'Кэшбэк 1-5%, бесплатное обслуживание', 'Паспорт'),
            (4, 'card', 'Alfa Travel', 4900, 4900, 12, 12, 0, 0, 'Мили за покупки, страховка путешествий', 'Паспорт'),
        ]
        
        cursor.executemany('''
            INSERT INTO products (bank_id, product_type, product_name, interest_rate_min, 
            interest_rate_max, term_min, term_max, amount_min, amount_max, features, requirements)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', cards_data)
        
        # Добавляем паттерны анализа
        patterns = [
            ('credit_analysis', 'кредит,заем,ссуда', 
             '📊 Анализ кредитных продуктов по запросу: "{query}"\n\n{analysis}\n\n💡 Рекомендации:\n{recommendations}',
             'credit_comparison'),
            
            ('deposit_analysis', 'вклад,депозит,накопление', 
             '💰 Анализ депозитных продуктов по запросу: "{query}"\n\n{analysis}\n\n🏦 Лучшие предложения:\n{offers}',
             'deposit_comparison'),
            
            ('card_analysis', 'карта,кэшбэк,платеж', 
             '💳 Анализ карточных продуктов по запросу: "{query}"\n\n{analysis}\n\n🎁 Сравнение условий:\n{comparison}',
             'card_comparison'),
            
            ('mortgage_analysis', 'ипотека,недвижимость,квартира', 
             '🏠 Анализ ипотечных программ по запросу: "{query}"\n\n{analysis}\n\n📈 Рыночные тренды:\n{trends}',
             'mortgage_comparison'),
            
            ('comparison_analysis', 'сравн,отлич,лучш', 
             '⚖️ Сравнительный анализ по запросу: "{query}"\n\n{analysis}\n\n🏆 Победители по категориям:\n{winners}',
             'multi_bank_comparison'),
            
            ('general_analysis', 'анализ,обзор,исследование', 
             '🔍 Профессиональный анализ банковского рынка: "{query}"\n\n{analysis}\n\n📋 Ключевые выводы:\n{conclusions}',
             'market_analysis')
        ]
        
        cursor.executemany('''
            INSERT INTO analysis_patterns (pattern_type, keywords, response_template, analysis_method)
            VALUES (?, ?, ?, ?)
        ''', patterns)
        
        # Добавляем сравнения
        comparisons_data = [
            # Кредитные ставки
            ('credit', 'Минимальная ставка', '9.9%', 'Тинькофф', 5),
            ('credit', 'Минимальная ставка', '10.9%', 'Альфа-Банк', 4),
            ('credit', 'Минимальная ставка', '11.9%', 'Сбербанк', 3),
            ('credit', 'Минимальная ставка', '12.5%', 'ВТБ', 2),
            
            # Вклады
            ('deposit', 'Максимальная ставка', '8.1%', 'Тинькофф', 5),
            ('deposit', 'Максимальная ставка', '7.6%', 'Альфа-Банк', 4),
            ('deposit', 'Максимальная ставка', '7.3%', 'ВТБ', 3),
            ('deposit', 'Максимальная ставка', '7.1%', 'Сбербанк', 2),
            
            # Обслуживание карт
            ('card', 'Стоимость обслуживания', '0 руб/год', 'Тинькофф Black', 5),
            ('card', 'Стоимость обслуживания', '99 руб/год', 'Тинькофф Black', 4),
            ('card', 'Стоимость обслуживания', '1890 руб/год', 'Tinkoff Platinum', 3),
            ('card', 'Стоимость обслуживания', '15000 руб/год', 'Сбербанк Premier', 2),
            
            # Кэшбэк
            ('card', 'Максимальный кэшбэк', '30%', 'Tinkoff Platinum', 5),
            ('card', 'Максимальный кэшбэк', '10%', 'Alfa Travel', 4),
            ('card', 'Максимальный кэшбэк', '5%', 'Сбербанк Premier', 3),
            ('card', 'Максимальный кэшбэк', '1.5%', 'Карта Халва', 2),
        ]
        
        cursor.executemany('''
            INSERT INTO comparisons (product_type, parameter_name, parameter_value, bank_name, weight)
            VALUES (?, ?, ?, ?, ?)
        ''', comparisons_data)
        
        # Добавляем рекомендации
        recommendations_data = [
            ('low_income', 'Сбербанк', 'Рекомендуем кредитные карты с льготным периодом и потребительские кредиты с минимальной ставкой для зарплатных клиентов', 1),
            ('high_income', 'Альфа-Банк', 'Премиальные продукты с индивидуальным обслуживанием и повышенным кэшбэком', 1),
            ('digital_user', 'Тинькофф', 'Полностью цифровые продукты с максимальным кэшбэком и удобным мобильным приложением', 1),
            ('mortgage', 'Сбербанк', 'Ипотечные программы с государственной поддержкой и самыми низкими ставками на рынке', 1),
            ('savings', 'Тинькофф', 'Вклады с максимальной процентной ставкой и онлайн-управлением', 1),
            ('business', 'ВТБ', 'Корпоративные программы и бизнес-кредиты с льготными условиями', 1),
            ('travel', 'Альфа-Банк', 'Карты с бонусными милями и страховками для путешественников', 1),
            ('students', 'Сбербанк', 'Специальные программы для студентов с минимальными требованиями', 1),
        ]
        
        cursor.executemany('''
            INSERT INTO recommendations (scenario, bank_name, recommendation_text, priority)
            VALUES (?, ?, ?, ?)
        ''', recommendations_data)
    
    def analyze_query(self, query):
        """Анализ запроса пользователя и генерация ответа"""
        query_lower = query.lower()
        
        # Определяем тип анализа
        analysis_type = self._detect_analysis_type(query_lower)
        
        # Получаем соответствующий паттерн
        pattern = self._get_analysis_pattern(analysis_type)
        
        if not pattern:
            return self._get_general_response(query)
        
        # Выполняем анализ в зависимости от типа
        analysis_result = self._perform_analysis(analysis_type, query)
        
        # Формируем ответ
        response = pattern['response_template'].format(
            query=query,
            analysis=analysis_result['analysis'],
            recommendations=analysis_result.get('recommendations', ''),
            offers=analysis_result.get('offers', ''),
            comparison=analysis_result.get('comparison', ''),
            trends=analysis_result.get('trends', ''),
            winners=analysis_result.get('winners', ''),
            conclusions=analysis_result.get('conclusions', '')
        )
        
        return response
    
    def _detect_analysis_type(self, query):
        """Определение типа анализа по запросу"""
        patterns = {
            'credit_analysis': ['кредит', 'заем', 'ссуда', 'взять деньги'],
            'deposit_analysis': ['вклад', 'депозит', 'накопить', 'сбережен'],
            'card_analysis': ['карта', 'кэшбэк', 'платеж', 'расчет'],
            'mortgage_analysis': ['ипотек', 'недвижимость', 'квартир', 'дом'],
            'comparison_analysis': ['сравн', 'отлич', 'лучш', 'выбор'],
            'general_analysis': ['анализ', 'обзор', 'исследование', 'тренд']
        }
        
        for pattern_type, keywords in patterns.items():
            if any(keyword in query for keyword in keywords):
                return pattern_type
        
        return 'general_analysis'
    
    def _get_analysis_pattern(self, analysis_type):
        """Получение паттерна анализа из базы"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT pattern_type, keywords, response_template, analysis_method 
            FROM analysis_patterns WHERE pattern_type = ?
        ''', (analysis_type,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'pattern_type': result[0],
                'keywords': result[1],
                'response_template': result[2],
                'analysis_method': result[3]
            }
        return None
    
    def _perform_analysis(self, analysis_type, query):
        """Выполнение анализа в зависимости от типа"""
        if analysis_type == 'credit_analysis':
            return self._analyze_credits(query)
        elif analysis_type == 'deposit_analysis':
            return self._analyze_deposits(query)
        elif analysis_type == 'card_analysis':
            return self._analyze_cards(query)
        elif analysis_type == 'mortgage_analysis':
            return self._analyze_mortgage(query)
        elif analysis_type == 'comparison_analysis':
            return self._analyze_comparison(query)
        else:
            return self._analyze_general(query)
    
    def _analyze_credits(self, query):
        """Анализ кредитных продуктов"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT b.name, p.product_name, p.interest_rate_min, p.interest_rate_max, 
                   p.term_min, p.term_max, p.amount_min, p.amount_max, p.features
            FROM products p
            JOIN banks b ON p.bank_id = b.id
            WHERE p.product_type = 'credit'
            ORDER BY p.interest_rate_min ASC
        ''')
        
        products = cursor.fetchall()
        conn.close()
        
        analysis = "📈 **Сравнение кредитных ставок:**\n\n"
        
        for product in products[:5]:  # Топ-5 предложений
            bank, name, rate_min, rate_max, term_min, term_max, amount_min, amount_max, features = product
            analysis += f"🏦 **{bank}** - {name}\n"
            analysis += f"   • Ставка: {rate_min}%-{rate_max}%\n"
            analysis += f"   • Срок: {term_min}-{term_max} мес\n"
            analysis += f"   • Сумма: {amount_min:,}-{amount_max:,} руб\n"
            analysis += f"   • Особенности: {features}\n\n"
        
        # Получаем рекомендации
        recommendations = self._get_recommendations('credit')
        
        return {
            'analysis': analysis,
            'recommendations': recommendations
        }
    
    def _analyze_deposits(self, query):
        """Анализ депозитных продуктов"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT b.name, p.product_name, p.interest_rate_max, p.term_min, 
                   p.features, p.requirements
            FROM products p
            JOIN banks b ON p.bank_id = b.id
            WHERE p.product_type = 'deposit'
            ORDER BY p.interest_rate_max DESC
        ''')
        
        deposits = cursor.fetchall()
        conn.close()
        
        analysis = "💰 **Топ вкладов по доходности:**\n\n"
        
        for deposit in deposits[:5]:
            bank, name, rate_max, term_min, features, requirements = deposit
            analysis += f"🏦 **{bank}** - {name}\n"
            analysis += f"   • Макс. ставка: {rate_max}%\n"
            analysis += f"   • Мин. срок: {term_min} мес\n"
            analysis += f"   • Условия: {features}\n\n"
        
        offers = "🎯 **Лучшие предложения:**\n"
        offers += "• Тинькофф - максимальная ставка 8.1%\n"
        offers += "• Альфа-Банк - премиальные условия 7.6%\n"
        offers += "• ВТБ - ежемесячная капитализация 7.3%\n"
        offers += "• Сбербанк - надежность и доступность 7.1%"
        
        return {
            'analysis': analysis,
            'offers': offers
        }
    
    def _analyze_cards(self, query):
        """Анализ карточных продуктов"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT b.name, p.product_name, p.interest_rate_min, p.features
            FROM products p
            JOIN banks b ON p.bank_id = b.id
            WHERE p.product_type = 'card'
            ORDER BY p.interest_rate_min ASC
        ''')
        
        cards = cursor.fetchall()
        conn.close()
        
        analysis = "💳 **Обзор карточных продуктов:**\n\n"
        
        for card in cards:
            bank, name, cost, features = card
            analysis += f"🏦 **{bank}** - {name}\n"
            analysis += f"   • Стоимость: {cost} руб/год\n"
            analysis += f"   • Преимущества: {features}\n\n"
        
        comparison = "📊 **Сравнение кэшбэка:**\n"
        comparison += "• Tinkoff Platinum - до 30%\n"
        comparison += "• Alfa Travel - до 10%\n"
        comparison += "• Сбербанк Premier - до 5%\n"
        comparison += "• Карта Халва - 1.5%"
        
        return {
            'analysis': analysis,
            'comparison': comparison
        }
    
    def _analyze_mortgage(self, query):
        """Анализ ипотечных программ"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT b.name, p.product_name, p.interest_rate_min, p.amount_max, p.features
            FROM products p
            JOIN banks b ON p.bank_id = b.id
            WHERE p.product_type = 'credit' AND p.product_name LIKE '%ипотек%'
            ORDER BY p.interest_rate_min ASC
        ''')
        
        mortgages = cursor.fetchall()
        conn.close()
        
        analysis = "🏠 **Ипотечные программы:**\n\n"
        
        for mortgage in mortgages:
            bank, name, rate_min, amount_max, features = mortgage
            analysis += f"🏦 **{bank}** - {name}\n"
            analysis += f"   • Ставка от: {rate_min}%\n"
            analysis += f"   • Макс. сумма: {amount_max:,} руб\n"
            analysis += f"   • Условия: {features}\n\n"
        
        trends = "📈 **Рыночные тренды 2024:**\n"
        trends += "• Снижение ставок по госпрограммам\n"
        trends += "• Рост доли онлайн-оформления\n"
        trends += "• Увеличение срока кредитования\n"
        trends += "• Развитие семейной ипотеки"
        
        return {
            'analysis': analysis,
            'trends': trends
        }
    
    def _analyze_comparison(self, query):
        """Сравнительный анализ"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Получаем лучшие предложения по разным категориям
        cursor.execute('''
            SELECT product_type, parameter_name, bank_name, parameter_value
            FROM comparisons 
            WHERE weight >= 4
            ORDER BY product_type, weight DESC
        ''')
        
        comparisons = cursor.fetchall()
        conn.close()
        
        analysis = "⚖️ **Сравнительный анализ банков:**\n\n"
        
        current_type = None
        for comp in comparisons:
            product_type, param_name, bank_name, param_value = comp
            
            if product_type != current_type:
                analysis += f"📋 **{product_type.upper()}:**\n"
                current_type = product_type
            
            analysis += f"   • {bank_name}: {param_name} - {param_value}\n"
        
        winners = "🏆 **Победители по категориям:**\n"
        winners += "• Кредиты: Тинькофф (ставка от 9.9%)\n"
        winners += "• Вклады: Тинькофф (до 8.1%)\n"
        winners += "• Карты: Тинькофф Black (0 руб/год)\n"
        winners += "• Цифровизация: Тинькофф (98/100 баллов)\n"
        winners += "• Надежность: Сбербанк (44.5% рынка)"
        
        return {
            'analysis': analysis,
            'winners': winners
        }
    
    def _analyze_general(self, query):
        """Общий анализ банковского рынка"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT name, market_share, digital_score, type
            FROM banks 
            ORDER BY market_share DESC
        ''')
        
        banks = cursor.fetchall()
        conn.close()
        
        analysis = "🏛️ **Структура банковского рынка:**\n\n"
        
        for bank in banks:
            name, share, digital, bank_type = bank
            analysis += f"🏦 **{name}** ({bank_type})\n"
            analysis += f"   • Доля рынка: {share}%\n"
            analysis += f"   • Цифровизация: {digital}/100\n\n"
        
        conclusions = "🔍 **Ключевые выводы:**\n"
        conclusions += "• Лидер рынка - Сбербанк (44.5%)\n"
        conclusions += "• Самый цифровой - Тинькофф (98/100)\n"
        conclusions += "• Премиум-сегмент - Альфа-Банк\n"
        conclusions += "• Государственные банки доминируют\n"
        conclusions += "• Растет доля онлайн-банкинга"
        
        return {
            'analysis': analysis,
            'conclusions': conclusions
        }
    
    def _get_recommendations(self, product_type):
        """Получение рекомендаций по типу продукта"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT bank_name, recommendation_text 
            FROM recommendations 
            WHERE scenario LIKE ? 
            ORDER BY priority DESC
        ''', (f'%{product_type}%',))
        
        recs = cursor.fetchall()
        conn.close()
        
        if not recs:
            return "💡 Рекомендуем обратиться к финансовому консультанту для персонализированных рекомендаций."
        
        recommendations = ""
        for bank, text in recs[:3]:  # Топ-3 рекомендации
            recommendations += f"• **{bank}**: {text}\n"
        
        return recommendations
    
    def _get_general_response(self, query):
        """Общий ответ при неопределенном запросе"""
        return f"""🤖 **ИИ-ассистент Сбера анализирует запрос:** "{query}"

💼 **Доступные виды анализа:**
• Кредитные продукты и ставки
• Депозитные предложения  
• Карточные продукты и кэшбэк
• Ипотечные программы
• Сравнительный анализ банков
• Обзор рынка

🎯 **Для точного анализа уточните запрос, например:**
"Сравни кредитные ставки Сбера и Тинькофф"
"Какие вклады самые выгодные в 2024?"
"Ипотека с господдержкой - условия"
"Лучшие карты с кэшбэком"

📊 **База знаний содержит:** 8 банков, 15+ продуктов, 50+ параметров сравнения"""