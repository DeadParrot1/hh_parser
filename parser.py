import requests
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import time
import json
from typing import List, Dict, Optional
import os

class HeadHunterParser:
    def __init__(self):
        self.base_url = "https://api.hh.ru/vacancies"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
    def get_vacancies(self, search_text: str = "Data Engineer", area: str = "113", 
                     per_page: int = 100, pages: int = 20) -> List[Dict]:
        """
        Получает вакансии с HeadHunter API
        
        Args:
            search_text: Поисковый запрос
            area: ID региона (113 - Россия)
            per_page: Количество вакансий на страницу (максимум 100)
            pages: Количество страниц для парсинга
        """
        all_vacancies = []
        
        for page in range(pages):
            params = {
                'text': search_text,
                'area': area,
                'per_page': per_page,
                'page': page,
                'only_with_salary': True  # Только вакансии с указанной зарплатой
            }
            
            try:
                response = self.session.get(self.base_url, params=params)
                response.raise_for_status()
                
                data = response.json()
                vacancies = data.get('items', [])
                
                if not vacancies:
                    print(f"Страница {page + 1}: нет вакансий")
                    break
                
                all_vacancies.extend(vacancies)
                print(f"Страница {page + 1}: получено {len(vacancies)} вакансий")
                
                # Пауза между запросами
                time.sleep(0.5)
                
            except requests.RequestException as e:
                print(f"Ошибка при получении страницы {page + 1}: {e}")
                continue
        
        return all_vacancies
    
    def get_vacancy_details(self, vacancy_id: str) -> Optional[Dict]:
        """Получает детальную информацию о вакансии"""
        try:
            response = self.session.get(f"{self.base_url}/{vacancy_id}")
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Ошибка при получении деталей вакансии {vacancy_id}: {e}")
            return None
    
    def normalize_salary(self, salary_data: Dict) -> Dict:
        """
        Нормализует зарплатные данные, приводя их к рублям
        
        Args:
            salary_data: Словарь с данными о зарплате
        """
        if not salary_data:
            return {'from': None, 'to': None, 'currency': 'RUR', 'gross': None}
        
        currency = salary_data.get('currency', 'RUR')
        gross = salary_data.get('gross', True)
        
        # Курсы валют (примерные, в реальном проекте лучше использовать API)
        currency_rates = {
            'USD': 95.0,
            'EUR': 103.0,
            'KZT': 0.2,
            'BYR': 0.03,
            'UAH': 2.5,
            'RUR': 1.0,
            'RUB': 1.0
        }
        
        rate = currency_rates.get(currency, 1.0)
        
        salary_from = salary_data.get('from')
        salary_to = salary_data.get('to')
        
        if salary_from:
            salary_from = int(salary_from * rate)
        if salary_to:
            salary_to = int(salary_to * rate)
        
        return {
            'from': salary_from,
            'to': salary_to,
            'currency': 'RUR',
            'gross': gross
        }
    
    def process_vacancies(self, vacancies: List[Dict]) -> pd.DataFrame:
        """
        Обрабатывает список вакансий и возвращает DataFrame
        """
        processed_data = []
        
        for vacancy in vacancies:
            # Получаем детальную информацию о вакансии
            details = self.get_vacancy_details(vacancy['id'])
            if not details:
                continue
            
            # Нормализуем зарплату
            salary = self.normalize_salary(details.get('salary'))
            
            # Извлекаем ключевые данные
            vacancy_data = {
                'id': vacancy['id'],
                'name': vacancy['name'],
                'company': vacancy['employer']['name'],
                'area': vacancy['area']['name'],
                'salary_from': salary['from'],
                'salary_to': salary['to'],
                'salary_currency': salary['currency'],
                'salary_gross': salary['gross'],
                'experience': details.get('experience', {}).get('name', 'Не указано'),
                'employment': details.get('employment', {}).get('name', 'Не указано'),
                'schedule': details.get('schedule', {}).get('name', 'Не указано'),
                'published_at': vacancy['published_at'],
                'url': vacancy['alternate_url'],
                'requirements': details.get('description', '')[:500] + '...' if details.get('description') else ''
            }
            
            processed_data.append(vacancy_data)
            time.sleep(0.2)  # Пауза между запросами
        
        return pd.DataFrame(processed_data)
    
    def save_to_csv(self, df: pd.DataFrame, filename: str = None):
        """Сохраняет DataFrame в CSV файл"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"data_engineer_vacancies_{timestamp}.csv"
        
        df.to_csv(filename, index=False, encoding='utf-8')
        print(f"Данные сохранены в файл: {filename}")
    
    def create_dashboard(self, df: pd.DataFrame):
        """
        Создает дашборд с визуализацией данных о зарплатах
        """
        # Настройка стиля
        plt.style.use('seaborn-v0_8')
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Анализ зарплат выбранной профессии в России', fontsize=16, fontweight='bold')
        
        # 1. Распределение зарплат (from)
        ax1 = axes[0, 0]
        salary_from = df['salary_from'].dropna()
        ax1.hist(salary_from, bins=30, alpha=0.7, color='skyblue', edgecolor='black')
        ax1.set_title('Распределение минимальных зарплат')
        ax1.set_xlabel('Зарплата (руб.)')
        ax1.set_ylabel('Количество вакансий')
        ax1.grid(True, alpha=0.3)
        
        # 2. Топ-10 компаний по количеству вакансий
        ax2 = axes[0, 1]
        company_counts = df['company'].value_counts().head(10)
        company_counts.plot(kind='bar', ax=ax2, color='lightcoral')
        ax2.set_title('Топ-10 компаний по количеству вакансий')
        ax2.set_xlabel('Компания')
        ax2.set_ylabel('Количество вакансий')
        ax2.tick_params(axis='x', rotation=45)
        
        # 3. Зарплаты по городам
        ax3 = axes[1, 0]
        city_salary = df.groupby('area')['salary_from'].agg(['mean', 'count']).reset_index()
        city_salary = city_salary[city_salary['count'] >= 3].sort_values('mean', ascending=False).head(10)
        
        bars = ax3.bar(range(len(city_salary)), city_salary['mean'], color='lightgreen')
        ax3.set_title('Средние зарплаты по городам (мин. 3 вакансии)')
        ax3.set_xlabel('Город')
        ax3.set_ylabel('Средняя зарплата (руб.)')
        ax3.set_xticks(range(len(city_salary)))
        ax3.set_xticklabels(city_salary['area'], rotation=45)
        
        # Добавляем значения на столбцы
        for i, (bar, count) in enumerate(zip(bars, city_salary['count'])):
            ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5000,
                    f'n={count}', ha='center', va='bottom', fontsize=8)
        
        # 4. Зарплаты по уровню опыта
        ax4 = axes[1, 1]
        experience_salary = df.groupby('experience')['salary_from'].agg(['mean', 'count']).reset_index()
        experience_salary = experience_salary.sort_values('mean', ascending=False)
        
        bars = ax4.bar(range(len(experience_salary)), experience_salary['mean'], color='gold')
        ax4.set_title('Средние зарплаты по уровню опыта')
        ax4.set_xlabel('Уровень опыта')
        ax4.set_ylabel('Средняя зарплата (руб.)')
        ax4.set_xticks(range(len(experience_salary)))
        ax4.set_xticklabels(experience_salary['experience'], rotation=45)
        
        # Добавляем значения на столбцы
        for i, (bar, count) in enumerate(zip(bars, experience_salary['count'])):
            ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5000,
                    f'n={count}', ha='center', va='bottom', fontsize=8)
        
        plt.tight_layout()
        
        # Сохраняем дашборд
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dashboard_filename = f"data_engineer_dashboard_{timestamp}.png"
        plt.savefig(dashboard_filename, dpi=300, bbox_inches='tight')
        print(f"Дашборд сохранен в файл: {dashboard_filename}")
        
        plt.show()
    
    def print_statistics(self, df: pd.DataFrame):
        """Выводит статистику по собранным данным"""
        print("\n" + "="*50)
        print("СТАТИСТИКА ПО СОБРАННЫМ ДАННЫМ")
        print("="*50)
        
        print(f"Общее количество вакансий: {len(df)}")
        
        salary_from = df['salary_from'].dropna()
        if len(salary_from) > 0:
            print(f"Минимальная зарплата: {salary_from.min():,.0f} руб.")
            print(f"Максимальная зарплата: {salary_from.max():,.0f} руб.")
            print(f"Средняя зарплата: {salary_from.mean():,.0f} руб.")
            print(f"Медианная зарплата: {salary_from.median():,.0f} руб.")
        
        print(f"\nТоп-5 городов по количеству вакансий:")
        top_cities = df['area'].value_counts().head(5)
        for city, count in top_cities.items():
            print(f"  {city}: {count} вакансий")
        
        print(f"\nТоп-5 компаний по количеству вакансий:")
        top_companies = df['company'].value_counts().head(5)
        for company, count in top_companies.items():
            print(f"  {company}: {count} вакансий")
        
        print(f"\nРаспределение по уровню опыта:")
        experience_dist = df['experience'].value_counts()
        for exp, count in experience_dist.items():
            print(f"  {exp}: {count} вакансий")

def main():
    """Основная функция для запуска парсера"""
    parser = HeadHunterParser()
    
    print("Запуск парсера вакансий HeadHunter...")
    print("Поиск вакансий 'Data Engineer' с указанной зарплатой...")
    
    # Получаем вакансии
    vacancies = parser.get_vacancies(
        search_text="Data Engineer",
        pages=5,  # Начинаем с 5 страниц для тестирования
        per_page=50
    )
    
    if not vacancies:
        print("Не удалось получить вакансии. Проверьте подключение к интернету.")
        return
    
    print(f"\nПолучено {len(vacancies)} вакансий")
    
    # Обрабатываем данные
    print("Обработка данных...")
    df = parser.process_vacancies(vacancies)
    
    if df.empty:
        print("Не удалось обработать данные.")
        return
    
    # Сохраняем в CSV
    parser.save_to_csv(df)
    
    # Выводим статистику
    parser.print_statistics(df)
    
    # Создаем дашборд
    print("\nСоздание дашборда...")
    parser.create_dashboard(df)
    
    print("\nПарсинг завершен успешно!")

if __name__ == "__main__":
    main()
