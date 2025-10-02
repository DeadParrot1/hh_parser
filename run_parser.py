"""
Простой скрипт для быстрого запуска парсера HeadHunter
"""

from parser import HeadHunterParser
import sys

def quick_parse(search_query="Data Engineer", pages=5, per_page=50):
    """
    Быстрый парсинг с настройками по умолчанию
    
    Args:
        search_query: Поисковый запрос
        pages: Количество страниц
        per_page: Вакансий на страницу
    """
    print(f"🚀 Запуск парсера HeadHunter")
    print(f"🔍 Поисковый запрос: {search_query}")
    print(f"📄 Страниц: {pages}")
    print(f"📊 Вакансий на страницу: {per_page}")
    print("-" * 50)
    
    parser = HeadHunterParser()
    
    # Получаем вакансии
    print("📡 Получение вакансий...")
    vacancies = parser.get_vacancies(
        search_text=search_query,
        pages=pages,
        per_page=per_page
    )
    
    if not vacancies:
        print("❌ Не удалось получить вакансии")
        return
    
    print(f"✅ Получено {len(vacancies)} вакансий")
    
    # Обрабатываем данные
    print("⚙️  Обработка данных...")
    df = parser.process_vacancies(vacancies)
    
    if df.empty:
        print("❌ Не удалось обработать данные")
        return
    
    # Сохраняем в CSV
    print("💾 Сохранение в CSV...")
    parser.save_to_csv(df)
    
    # Выводим статистику
    print("📈 Статистика:")
    parser.print_statistics(df)
    
    # Создаем дашборд
    print("📊 Создание дашборда...")
    parser.create_dashboard(df)
    
    print("🎉 Парсинг завершен успешно!")
    return df

def interactive_mode():
    """Интерактивный режим с выбором параметров"""
    print("🎯 ИНТЕРАКТИВНЫЙ РЕЖИМ ПАРСЕРА")
    print("=" * 40)
    
    # Запрос поисковой фразы
    search_query = input("Введите поисковый запрос (по умолчанию 'Data Engineer'): ").strip()
    if not search_query:
        search_query = "Data Engineer"
    
    # Запрос количества страниц
    try:
        pages = int(input("Количество страниц для парсинга (по умолчанию 5): ") or "5")
    except ValueError:
        pages = 5
    
    # Запрос количества вакансий на страницу
    try:
        per_page = int(input("Вакансий на страницу (по умолчанию 50, максимум 100): ") or "50")
        per_page = min(per_page, 100)  # Ограничиваем максимумом API
    except ValueError:
        per_page = 50
    
    print(f"\nПараметры парсинга:")
    print(f"  🔍 Запрос: {search_query}")
    print(f"  📄 Страниц: {pages}")
    print(f"  📊 На странице: {per_page}")
    print(f"  📈 Ожидаемое количество вакансий: до {pages * per_page}")
    
    confirm = input("\nНачать парсинг? (y/n): ").lower().strip()
    if confirm in ['y', 'yes', 'да', 'д']:
        return quick_parse(search_query, pages, per_page)
    else:
        print("❌ Парсинг отменен")
        return None

def main():
    """Главная функция"""
    if len(sys.argv) > 1:
        # Режим командной строки
        if sys.argv[1] == "interactive":
            interactive_mode()
        elif sys.argv[1] == "quick":
            # Быстрый режим с параметрами по умолчанию
            quick_parse()
        else:
            # Пользовательские параметры
            search_query = sys.argv[1] if len(sys.argv) > 1 else "Data Engineer"
            pages = int(sys.argv[2]) if len(sys.argv) > 2 else 5
            per_page = int(sys.argv[3]) if len(sys.argv) > 3 else 50
            
            quick_parse(search_query, pages, per_page)
    else:
        # Интерактивный режим по умолчанию
        interactive_mode()

if __name__ == "__main__":
    main()
