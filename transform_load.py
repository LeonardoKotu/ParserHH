import json
import pandas as pd
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import sqlite3
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base = declarative_base()

# Определение ключевых слов для технологий
TECH_KEYWORDS = {
    'python': ['python', 'pandas', 'numpy', 'scikit-learn', 'scipy', 'matplotlib', 'seaborn'],
    'sql': ['sql', 'postgresql', 'mysql', 'clickhouse', 'greenplum', 'oracle'],
    'bigdata': ['hadoop', 'spark', 'kafka', 'hive', 'airflow', 'hbase', 'cassandra'],
    'cloud': ['aws', 'azure', 'gcp', 'google cloud', 'amazon web services'],
    'ml': ['tensorflow', 'pytorch', 'keras', 'xgboost', 'lightgbm', 'catboost'],
    'bi': ['tableau', 'power bi', 'superset', 'metabase', 'qlik'],
    'containers': ['docker', 'kubernetes', 'k8s'],
    'etl': ['airflow', 'luigi', 'dagster', 'prefect', 'dbt'],
    'nosql': ['mongodb', 'redis', 'elasticsearch'],
    'mlops': ['mlflow', 'kubeflow', 'seldon']
}

# Ключевые слова для уровней
JUNIOR_KEYWORDS = ['junior', 'младший', 'начинающий', 'стажер', 'intern', 'trainee']
MIDDLE_KEYWORDS = ['middle', 'средний', 'опытный']
SENIOR_KEYWORDS = ['senior', 'ведущий', 'старший', 'team lead', 'руководитель']

class SalaryConverter:
    """Класс для конвертации зарплат в рубли"""
    
    # Примерные курсы валют (можно заменить на актуальные из API)
    EXCHANGE_RATES = {
        'RUR': 1.0,
        'RUB': 1.0,
        'USD': 90.0,  # Заменить на актуальный курс
        'EUR': 100.0,  # Заменить на актуальный курс
        'KZT': 0.2,    # Заменить на актуальный курс
    }
    
    @staticmethod
    def convert_to_rub(salary_data: Optional[Dict]) -> Optional[Tuple[float, float]]:
        """Конвертирует зарплату в рубли"""
        if not salary_data:
            return None
        
        try:
            currency = salary_data.get('currency', 'RUR')
            from_salary = salary_data.get('from')
            to_salary = salary_data.get('to')
            
            rate = SalaryConverter.EXCHANGE_RATES.get(currency.upper(), 1.0)
            
            if from_salary and to_salary:
                return (from_salary * rate, to_salary * rate)
            elif from_salary:
                return (from_salary * rate, None)
            elif to_salary:
                return (None, to_salary * rate)
            else:
                return None
        except Exception as e:
            logger.error(f"Error converting salary: {e}")
            return None
    
    @staticmethod
    def calculate_average_salary(salary_tuple: Optional[Tuple]) -> Optional[float]:
        """Рассчитывает среднюю зарплату из диапазона"""
        if not salary_tuple:
            return None
        
        from_sal, to_sal = salary_tuple
        
        if from_sal and to_sal:
            return (from_sal + to_sal) / 2
        elif from_sal:
            return from_sal * 1.2  # Примерная оценка
        elif to_sal:
            return to_sal * 0.8  # Примерная оценка
        else:
            return None

class TechnologyExtractor:
    """Класс для извлечения технологий из описания вакансии"""
    
    @staticmethod
    def extract_technologies(description: str) -> List[str]:
        """Извлекает технологии из описания вакансии"""
        if not description:
            return []
        
        description_lower = description.lower()
        technologies = []
        
        for category, keywords in TECH_KEYWORDS.items():
            for keyword in keywords:
                if re.search(r'\b' + re.escape(keyword) + r'\b', description_lower):
                    if category not in technologies:
                        technologies.append(category)
                    break
        
        return technologies
    
    @staticmethod
    def get_tech_stack_string(tech_list: List[str]) -> str:
        """Преобразует список технологий в строку"""
        return ', '.join(tech_list) if tech_list else ''

class LevelClassifier:
    """Класс для классификации уровня позиции"""
    
    @staticmethod
    def classify_level(title: str, description: str, salary: Optional[float]) -> str:
        """Определяет уровень позиции (Junior/Middle/Senior)"""
        text = (title + ' ' + (description or '')).lower()
        
        # Проверка по ключевым словам
        for keyword in SENIOR_KEYWORDS:
            if keyword in text:
                return 'Senior'
        
        for keyword in MIDDLE_KEYWORDS:
            if keyword in text:
                return 'Middle'
        
        for keyword in JUNIOR_KEYWORDS:
            if keyword in text:
                return 'Junior'
        
        # Если не нашли по ключевым словам, пытаемся определить по зарплате
        if salary:
            if salary < 100000:  # Примерные пороги
                return 'Junior'
            elif salary < 250000:
                return 'Middle'
            else:
                return 'Senior'
        
        return 'Unknown'

class DataTransformer:
    """Основной класс для трансформации данных"""
    
    def __init__(self):
        self.salary_converter = SalaryConverter()
        self.tech_extractor = TechnologyExtractor()
        self.level_classifier = LevelClassifier()
    
    def transform_vacancy(self, vacancy: Dict) -> Dict:
        """Трансформирует одну вакансию"""
        try:
            # Конвертация зарплаты
            salary_rub = None
            avg_salary = None
            
            if vacancy.get('salary'):
                salary_rub = self.salary_converter.convert_to_rub(vacancy['salary'])
                avg_salary = self.salary_converter.calculate_average_salary(salary_rub)
            
            # Извлечение технологий (нужен доступ к описанию)
            technologies = []
            # В текущей структуре данных нет описания, нужно дополнить парсер
            
            # Классификация уровня
            level = self.level_classifier.classify_level(
                vacancy.get('title', ''),
                '',  # Нет описания в текущих данных
                avg_salary
            )
            
            # Расчет конкурентности (примерная логика)
            # В реальности нужно получать данные о количестве откликов
            competitiveness = None
            
            return {
                'vacancy_id': vacancy.get('vacancy_id'),
                'title': vacancy.get('title'),
                'company': vacancy.get('company'),
                'city': vacancy.get('city'),
                'role': vacancy.get('role'),
                'salary_from': salary_rub[0] if salary_rub and salary_rub[0] else None,
                'salary_to': salary_rub[1] if salary_rub and salary_rub[1] else None,
                'salary_avg': avg_salary,
                'technologies': self.tech_extractor.get_tech_stack_string(technologies),
                'level': level,
                'competitiveness': competitiveness,
                'source': vacancy.get('source', 'hh'),
                'load_timestamp': vacancy.get('load_timestamp'),
                'raw_salary': json.dumps(vacancy.get('salary')) if vacancy.get('salary') else None
            }
            
        except Exception as e:
            logger.error(f"Error transforming vacancy {vacancy.get('vacancy_id')}: {e}")
            return None
    
    def transform_data(self, raw_data: List[Dict]) -> pd.DataFrame:
        """Трансформирует все данные"""
        transformed_data = []
        
        for vacancy in raw_data:
            transformed = self.transform_vacancy(vacancy)
            if transformed:
                transformed_data.append(transformed)
        
        df = pd.DataFrame(transformed_data)
        return df

# 2. Модели базы данных
class Vacancy(Base):
    __tablename__ = 'vacancies'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    vacancy_id = Column(String(100), unique=True, nullable=False)
    title = Column(String(500), nullable=False)
    company = Column(String(300))
    city = Column(String(100))
    role = Column(String(100))
    salary_from = Column(Float)
    salary_to = Column(Float)
    salary_avg = Column(Float)
    technologies = Column(Text)
    level = Column(String(50))
    competitiveness = Column(Float)
    source = Column(String(50))
    load_timestamp = Column(DateTime)
    raw_salary = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self):
        return f"<Vacancy {self.vacancy_id} - {self.title}>"

class CityStats(Base):
    __tablename__ = 'city_statistics'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    city = Column(String(100))
    role = Column(String(100))
    avg_salary = Column(Float)
    vacancy_count = Column(Integer)
    avg_competitiveness = Column(Float)
    calculation_date = Column(DateTime, default=datetime.now)
    
    def __repr__(self):
        return f"<CityStats {self.city} - {self.role}>"

# 3. Класс для загрузки данных в БД
class DataLoader:
    """Класс для загрузки данных в SQLite базу данных"""
    
    def __init__(self, db_path: str = 'vacancies_analytics.db'):
        self.db_path = db_path
        self.engine = create_engine(f'sqlite:///{db_path}')
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
    
    def load_data(self, df: pd.DataFrame):
        """Загружает DataFrame в базу данных"""
        session = self.Session()
        
        try:
            # Загружаем вакансии
            for _, row in df.iterrows():
                # Проверяем, есть ли уже такая вакансия
                existing = session.query(Vacancy).filter_by(vacancy_id=row['vacancy_id']).first()
                
                if existing:
                    # Обновляем существующую запись
                    existing.salary_from = row['salary_from']
                    existing.salary_to = row['salary_to']
                    existing.salary_avg = row['salary_avg']
                    existing.technologies = row['technologies']
                    existing.level = row['level']
                    existing.competitiveness = row['competitiveness']
                else:
                    # Создаем новую запись
                    vacancy = Vacancy(
                        vacancy_id=row['vacancy_id'],
                        title=row['title'],
                        company=row['company'],
                        city=row['city'],
                        role=row['role'],
                        salary_from=row['salary_from'],
                        salary_to=row['salary_to'],
                        salary_avg=row['salary_avg'],
                        technologies=row['technologies'],
                        level=row['level'],
                        competitiveness=row['competitiveness'],
                        source=row['source'],
                        load_timestamp=datetime.fromisoformat(row['load_timestamp']) if row['load_timestamp'] else None,
                        raw_salary=row['raw_salary']
                    )
                    session.add(vacancy)
            
            # Рассчитываем и сохраняем статистику по городам
            self.calculate_city_statistics(session, df)
            
            session.commit()
            logger.info(f"Successfully loaded {len(df)} vacancies to database")
            
        except Exception as e:
            session.rollback()
            logger.error(f"Error loading data to database: {e}")
            raise
        finally:
            session.close()
    
    def calculate_city_statistics(self, session, df: pd.DataFrame):
        """Рассчитывает статистику по городам"""
        try:
            # Группируем данные по городу и роли
            grouped = df.groupby(['city', 'role'])
            
            for (city, role), group in grouped:
                avg_salary = group['salary_avg'].mean()
                vacancy_count = len(group)
                avg_competitiveness = group['competitiveness'].mean() if 'competitiveness' in group.columns else None
                
                stats = CityStats(
                    city=city,
                    role=role,
                    avg_salary=float(avg_salary) if not pd.isna(avg_salary) else None,
                    vacancy_count=vacancy_count,
                    avg_competitiveness=float(avg_competitiveness) if avg_competitiveness and not pd.isna(avg_competitiveness) else None
                )
                session.add(stats)
                
        except Exception as e:
            logger.error(f"Error calculating city statistics: {e}")
            raise

# 4. Главный скрипт ETL
def run_etl_pipeline():
    """Запускает полный ETL пайплайн"""
    try:
        logger.info("Starting ETL pipeline...")
        
        # 1. Extract - загружаем сырые данные
        with open("vacancies_raw.json", "r", encoding="utf-8") as f:
            raw_data = json.load(f)
        
        logger.info(f"Loaded {len(raw_data)} raw vacancies")
        
        # 2. Transform - трансформируем данные
        transformer = DataTransformer()
        df_transformed = transformer.transform_data(raw_data)
        
        logger.info(f"Transformed {len(df_transformed)} vacancies")
        
        # 3. Load - загружаем в базу данных
        loader = DataLoader()
        loader.load_data(df_transformed)
        
        # 4. Сохраняем обработанные данные в CSV для анализа
        df_transformed.to_csv("vacancies_processed.csv", index=False, encoding='utf-8')
        
        logger.info("ETL pipeline completed successfully!")
        
        # Выводим сводную статистику
        print("\n=== Сводная статистика ===")
        print(f"Всего вакансий: {len(df_transformed)}")
        
        if not df_transformed.empty:
            print("\nСредние зарплаты по городам:")
            city_stats = df_transformed.groupby('city')['salary_avg'].mean()
            for city, salary in city_stats.items():
                print(f"{city}: {salary:,.0f} RUB" if salary else f"{city}: Нет данных")
            
            print("\nРаспределение по уровням:")
            level_stats = df_transformed['level'].value_counts()
            for level, count in level_stats.items():
                print(f"{level}: {count}")
            
            print("\nТоп технологий:")
            # Здесь можно добавить анализ технологий
            
    except Exception as e:
        logger.error(f"ETL pipeline failed: {e}")
        raise

# 5. Дополнительные утилиты
def create_analytical_queries():
    """Создает аналитические запросы к базе данных"""
    
    queries = {
        # Средняя зарплата по городам и ролям
        'avg_salary_by_city_role': """
            SELECT city, role, AVG(salary_avg) as avg_salary, COUNT(*) as count
            FROM vacancies
            WHERE salary_avg IS NOT NULL
            GROUP BY city, role
            ORDER BY avg_salary DESC
        """,
        
        # Количество вакансий по уровням
        'vacancies_by_level': """
            SELECT level, COUNT(*) as count, AVG(salary_avg) as avg_salary
            FROM vacancies
            GROUP BY level
            ORDER BY 
                CASE level 
                    WHEN 'Senior' THEN 1
                    WHEN 'Middle' THEN 2
                    WHEN 'Junior' THEN 3
                    ELSE 4
                END
        """,
        
        # Топ компаний по количеству вакансий
        'top_companies': """
            SELECT company, COUNT(*) as vacancy_count, 
                   AVG(salary_avg) as avg_salary
            FROM vacancies
            GROUP BY company
            HAVING COUNT(*) >= 3
            ORDER BY vacancy_count DESC
            LIMIT 10
        """,
        
        # Распределение технологий
        'technologies_distribution': """
            SELECT technologies, COUNT(*) as count
            FROM vacancies
            WHERE technologies IS NOT NULL AND technologies != ''
            GROUP BY technologies
            ORDER BY count DESC
            LIMIT 20
        """
    }
    
    return queries

def execute_analytics():
    """Выполняет аналитические запросы и сохраняет результаты"""
    loader = DataLoader()
    engine = loader.engine
    
    queries = create_analytical_queries()
    
    for query_name, query in queries.items():
        try:
            df = pd.read_sql_query(query, engine)
            df.to_csv(f"analytics_{query_name}.csv", index=False)
            print(f"\n=== {query_name} ===")
            print(df.head())
        except Exception as e:
            print(f"Error executing query {query_name}: {e}")

if __name__ == "__main__":
    # Запуск ETL пайплайна
    run_etl_pipeline()
    
    # Выполнение аналитических запросов
    execute_analytics()