"""
Пример использования парсера HeadHunter для различных сценариев
"""

from parser import HeadHunterParser
from utils import DataAnalyzer, compare_datasets
import pandas as pd

def example_basic_usage():
    """Базовый пример использования парсера"""
    print("=== БАЗОВЫЙ ПРИМЕР ===")
    
    # Создаем парсер
    parser = HeadHunterParser()
    
    # Получаем вакансии Data Engineer
    print("Получение вакансий...")
    vacancies = parser.get_vacancies(
        search_text="Data Engineer",
        pages=3,  # Небольшое количество для примера
        per_page=20
    )
    
    if vacancies:
        print(f"Получено {len(vacancies)} вакансий")
        
        # Обрабатываем данные
        df = parser.process_vacancies(vacancies)
        
        # Сохраняем в CSV
        parser.save_to_csv(df, "example_data_engineer.csv")
        
        # Выводим статистику
        parser.print_statistics(df)
        
        # Создаем дашборд
        parser.create_dashboard(df)
    else:
        print("Не удалось получить вакансии")

def example_multiple_searches():
    """Пример поиска по разным запросам"""
    print("\n=== ПОИСК ПО РАЗНЫМ ЗАПРОСАМ ===")
    
    parser = HeadHunterParser()
    
    # Список запросов для поиска
    search_queries = [
        "Data Engineer",
        "Data Scientist", 
        "Machine Learning Engineer",
        "Python Developer"
    ]
    
    all_data = {}
    
    for query in search_queries:
        print(f"\nПоиск по запросу: {query}")
        vacancies = parser.get_vacancies(
            search_text=query,
            pages=2,
            per_page=15
        )
        
        if vacancies:
            df = parser.process_vacancies(vacancies)
            filename = f"vacancies_{query.lower().replace(' ', '_')}.csv"
            parser.save_to_csv(df, filename)
            all_data[query] = filename
            print(f"Сохранено {len(df)} вакансий в {filename}")
    
    # Сравниваем результаты
    if len(all_data) > 1:
        print("\nСоздание сравнительного анализа...")
        compare_datasets(list(all_data.values()))

def example_advanced_analysis():
    """Пример расширенного анализа данных"""
    print("\n=== РАСШИРЕННЫЙ АНАЛИЗ ===")
    
    # Предполагаем, что у нас есть CSV файл с данными
    csv_file = "example_data_engineer.csv"
    
    try:
        # Создаем анализатор данных
        analyzer = DataAnalyzer(csv_file)
        
        # Получаем сводную статистику
        stats = analyzer.get_summary_statistics()
        print("\nСводная статистика:")
        for key, value in stats.items():
            print(f"  {key}: {value}")
        
        # Топ города
        print("\nТоп-5 городов:")
        top_cities = analyzer.get_top_cities(5)
        print(top_cities)
        
        # Топ компании
        print("\nТоп-5 компаний:")
        top_companies = analyzer.get_top_companies(5)
        print(top_companies)
        
        # Зарплаты по городам
        print("\nЗарплаты по городам:")
        city_salary = analyzer.get_salary_by_city(min_vacancies=2)
        print(city_salary.head(10))
        
        # Создаем расширенный дашборд
        analyzer.create_advanced_dashboard("advanced_dashboard.png")
        
        # Экспортируем детальный отчет
        analyzer.export_detailed_report("detailed_analysis_report.json")
        
    except FileNotFoundError:
        print(f"Файл {csv_file} не найден. Сначала запустите базовый пример.")

def example_custom_analysis():
    """Пример кастомного анализа данных"""
    print("\n=== КАСТОМНЫЙ АНАЛИЗ ===")
    
    try:
        # Загружаем данные
        df = pd.read_csv("example_data_engineer.csv")
        
        print("Кастомный анализ данных:")
        
        # Анализ по размеру компании (по количеству вакансий)
        company_sizes = df['company'].value_counts()
        print(f"\nКомпании с наибольшим количеством вакансий:")
        print(company_sizes.head(10))
        
        # Анализ вакансий с удаленной работой
        remote_vacancies = df[df['schedule'].str.contains('Удаленн', case=False, na=False)]
        print(f"\nУдаленных вакансий: {len(remote_vacancies)}")
        if len(remote_vacancies) > 0:
            print(f"Средняя зарплата удаленных позиций: {remote_vacancies['salary_from'].mean():,.0f} руб.")
        
        # Анализ по уровню опыта
        print(f"\nРаспределение по опыту:")
        experience_dist = df['experience'].value_counts()
        for exp, count in experience_dist.items():
            avg_salary = df[df['experience'] == exp]['salary_from'].mean()
            print(f"  {exp}: {count} вакансий, средняя зарплата: {avg_salary:,.0f} руб.")
        
        # Топ высокооплачиваемых позиций
        print(f"\nТоп-10 самых высокооплачиваемых позиций:")
        top_salaries = df.nlargest(10, 'salary_from')[
            ['name', 'company', 'salary_from', 'area', 'experience']
        ]
        print(top_salaries)
        
    except FileNotFoundError:
        print("Файл с данными не найден. Сначала запустите базовый пример.")

def example_currency_conversion():
    """Пример работы с конвертацией валют"""
    print("\n=== КОНВЕРТАЦИЯ ВАЛЮТ ===")
    
    parser = HeadHunterParser()
    
    # Примеры данных о зарплатах в разных валютах
    test_salaries = [
        {'from': 5000, 'to': 7000, 'currency': 'USD', 'gross': True},
        {'from': 4000, 'to': 6000, 'currency': 'EUR', 'gross': True},
        {'from': 150000, 'to': 200000, 'currency': 'KZT', 'gross': False},
        {'from': 80000, 'to': 120000, 'currency': 'RUR', 'gross': True},
    ]
    
    print("Примеры конвертации зарплат:")
    for i, salary in enumerate(test_salaries, 1):
        normalized = parser.normalize_salary(salary)
        print(f"{i}. {salary['currency']} {salary['from']}-{salary['to']} → "
              f"RUR {normalized['from']}-{normalized['to']}")

def main():
    """Основная функция с примерами"""
    print("ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ ПАРСЕРА HEADHUNTER")
    print("=" * 50)
    
    # Запускаем примеры
    example_basic_usage()
    example_currency_conversion()
    example_multiple_searches()
    example_advanced_analysis()
    example_custom_analysis()
    
    print("\n" + "=" * 50)
    print("ВСЕ ПРИМЕРЫ ЗАВЕРШЕНЫ!")

if __name__ == "__main__":
    main()
