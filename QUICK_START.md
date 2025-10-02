# 🚀 Быстрый старт

## Установка зависимостей

```bash
pip install -r requirements.txt
```

## Запуск парсера

### 1. Простой запуск (рекомендуется для начала)

```bash
python run_parser.py quick
```

### 2. Интерактивный режим

```bash
python run_parser.py interactive
```

### 3. Прямой запуск основного парсера

```bash
python parser.py
```

### 4. Запуск с пользовательскими параметрами

```bash
python run_parser.py "Python Developer" 3 30
```
*где: "Python Developer" - поисковый запрос, 3 - страницы, 30 - вакансий на страницу*

## Что получите

После запуска будут созданы файлы:

1. **CSV файл**: `data_engineer_vacancies_YYYYMMDD_HHMMSS.csv` - данные о вакансиях
2. **Дашборд**: `data_engineer_dashboard_YYYYMMDD_HHMMSS.png` - графики и визуализации

## Примеры использования

```bash
# Анализ разных профессий
python example_usage.py

# Расширенный анализ существующих данных
python -c "
from utils import DataAnalyzer
analyzer = DataAnalyzer('data_engineer_vacancies_20240101_120000.csv')
analyzer.create_advanced_dashboard()
"
```

## Настройка параметров

В файле `parser.py` в функции `main()` можно изменить:

```python
vacancies = parser.get_vacancies(
    search_text="Data Engineer",  # Поисковый запрос
    pages=5,                      # Количество страниц
    per_page=50                   # Вакансий на страницу (макс. 100)
)
```

## Ограничения

- HeadHunter API ограничивает количество запросов
- Рекомендуется делать паузы между запросами
- Максимум 100 вакансий на страницу

## Поддержка

При проблемах проверьте:
1. Подключение к интернету
2. Установленные зависимости
3. Ограничения API HeadHunter
