"""
Утилиты для работы с парсером HeadHunter
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import json
import os

class DataAnalyzer:
    """Класс для анализа собранных данных о вакансиях"""
    
    def __init__(self, csv_file_path: str):
        """
        Инициализация анализатора данных
        
        Args:
            csv_file_path: Путь к CSV файлу с данными
        """
        self.df = pd.read_csv(csv_file_path)
        self.prepare_data()
    
    def prepare_data(self):
        """Подготовка данных для анализа"""
        # Конвертируем даты
        self.df['published_at'] = pd.to_datetime(self.df['published_at'])
        
        # Создаем колонку с диапазоном зарплат
        self.df['salary_range'] = self.df.apply(
            lambda x: f"{x['salary_from']:,.0f} - {x['salary_to']:,.0f}" 
            if pd.notna(x['salary_from']) and pd.notna(x['salary_to']) 
            else f"{x['salary_from']:,.0f}+" if pd.notna(x['salary_from']) 
            else "Не указана", axis=1
        )
        
        # Создаем колонку с категорией зарплаты
        def categorize_salary(salary):
            if pd.isna(salary):
                return "Не указана"
            elif salary < 80000:
                return "До 80k"
            elif salary < 150000:
                return "80k - 150k"
            elif salary < 250000:
                return "150k - 250k"
            else:
                return "Свыше 250k"
        
        self.df['salary_category'] = self.df['salary_from'].apply(categorize_salary)
    
    def get_summary_statistics(self) -> dict:
        """Возвращает сводную статистику"""
        stats = {
            'total_vacancies': len(self.df),
            'cities_count': self.df['area'].nunique(),
            'companies_count': self.df['company'].nunique(),
            'with_salary_count': self.df['salary_from'].notna().sum()
        }
        
        if stats['with_salary_count'] > 0:
            salary_data = self.df['salary_from'].dropna()
            stats.update({
                'min_salary': salary_data.min(),
                'max_salary': salary_data.max(),
                'mean_salary': salary_data.mean(),
                'median_salary': salary_data.median(),
                'std_salary': salary_data.std()
            })
        
        return stats
    
    def get_top_cities(self, top_n: int = 10) -> pd.DataFrame:
        """Возвращает топ городов по количеству вакансий"""
        return self.df['area'].value_counts().head(top_n).reset_index()
    
    def get_top_companies(self, top_n: int = 10) -> pd.DataFrame:
        """Возвращает топ компаний по количеству вакансий"""
        return self.df['company'].value_counts().head(top_n).reset_index()
    
    def get_salary_by_city(self, min_vacancies: int = 3) -> pd.DataFrame:
        """Возвращает статистику зарплат по городам"""
        city_stats = self.df.groupby('area')['salary_from'].agg([
            'count', 'mean', 'median', 'min', 'max', 'std'
        ]).reset_index()
        
        # Фильтруем города с минимальным количеством вакансий
        city_stats = city_stats[city_stats['count'] >= min_vacancies]
        
        # Сортируем по средней зарплате
        city_stats = city_stats.sort_values('mean', ascending=False)
        
        return city_stats.round(0)
    
    def get_salary_by_experience(self) -> pd.DataFrame:
        """Возвращает статистику зарплат по уровню опыта"""
        exp_stats = self.df.groupby('experience')['salary_from'].agg([
            'count', 'mean', 'median', 'min', 'max'
        ]).reset_index()
        
        return exp_stats.sort_values('mean', ascending=False).round(0)
    
    def create_advanced_dashboard(self, save_path: str = None):
        """Создает расширенный дашборд"""
        fig, axes = plt.subplots(3, 2, figsize=(16, 18))
        fig.suptitle('Расширенный анализ зарплат выбранной профессии', fontsize=18, fontweight='bold')
        
        # 1. Распределение зарплат с квантилями
        ax1 = axes[0, 0]
        salary_data = self.df['salary_from'].dropna()
        ax1.hist(salary_data, bins=50, alpha=0.7, color='skyblue', edgecolor='black')
        
        # Добавляем линии квантилей
        percentiles = [25, 50, 75, 90]
        colors = ['red', 'orange', 'yellow', 'green']
        for p, color in zip(percentiles, colors):
            value = salary_data.quantile(p/100)
            ax1.axvline(value, color=color, linestyle='--', linewidth=2, 
                       label=f'{p}%: {value:,.0f} руб.')
        
        ax1.set_title('Распределение зарплат с квантилями')
        ax1.set_xlabel('Зарплата (руб.)')
        ax1.set_ylabel('Количество вакансий')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. Зарплаты по категориям
        ax2 = axes[0, 1]
        salary_categories = self.df['salary_category'].value_counts()
        colors_pie = ['lightcoral', 'lightskyblue', 'lightgreen', 'gold', 'lightpink']
        wedges, texts, autotexts = ax2.pie(salary_categories.values, 
                                          labels=salary_categories.index,
                                          autopct='%1.1f%%',
                                          colors=colors_pie)
        ax2.set_title('Распределение по категориям зарплат')
        
        # 3. Топ-15 городов по средней зарплате
        ax3 = axes[1, 0]
        city_salary = self.get_salary_by_city(min_vacancies=2).head(15)
        bars = ax3.barh(range(len(city_salary)), city_salary['mean'], color='lightgreen')
        ax3.set_yticks(range(len(city_salary)))
        ax3.set_yticklabels(city_salary['area'])
        ax3.set_title('Топ-15 городов по средней зарплате')
        ax3.set_xlabel('Средняя зарплата (руб.)')
        
        # Добавляем количество вакансий
        for i, (bar, count) in enumerate(zip(bars, city_salary['count'])):
            ax3.text(bar.get_width() + 5000, bar.get_y() + bar.get_height()/2,
                    f'n={count}', va='center', fontsize=8)
        
        # 4. Зарплаты по типу занятости
        ax4 = axes[1, 1]
        employment_salary = self.df.groupby('employment')['salary_from'].agg(['mean', 'count']).reset_index()
        employment_salary = employment_salary[employment_salary['count'] >= 3].sort_values('mean', ascending=True)
        
        bars = ax4.barh(range(len(employment_salary)), employment_salary['mean'], color='gold')
        ax4.set_yticks(range(len(employment_salary)))
        ax4.set_yticklabels(employment_salary['employment'])
        ax4.set_title('Средние зарплаты по типу занятости')
        ax4.set_xlabel('Средняя зарплата (руб.)')
        
        # 5. Тренд зарплат по времени (если есть данные за разные дни)
        ax5 = axes[2, 0]
        self.df['date'] = self.df['published_at'].dt.date
        daily_salary = self.df.groupby('date')['salary_from'].mean().reset_index()
        daily_salary['date'] = pd.to_datetime(daily_salary['date'])
        
        if len(daily_salary) > 1:
            ax5.plot(daily_salary['date'], daily_salary['salary_from'], 
                    marker='o', linewidth=2, markersize=6, color='purple')
            ax5.set_title('Динамика средних зарплат по дням')
            ax5.set_xlabel('Дата')
            ax5.set_ylabel('Средняя зарплата (руб.)')
            ax5.tick_params(axis='x', rotation=45)
        else:
            ax5.text(0.5, 0.5, 'Недостаточно данных\nдля анализа трендов', 
                    ha='center', va='center', transform=ax5.transAxes, fontsize=12)
            ax5.set_title('Динамика зарплат (недостаточно данных)')
        
        # 6. Корреляция между зарплатами from и to
        ax6 = axes[2, 1]
        salary_correlation = self.df[['salary_from', 'salary_to']].dropna()
        
        if len(salary_correlation) > 10:
            ax6.scatter(salary_correlation['salary_from'], salary_correlation['salary_to'], 
                       alpha=0.6, color='red')
            
            # Добавляем линию тренда
            z = np.polyfit(salary_correlation['salary_from'], salary_correlation['salary_to'], 1)
            p = np.poly1d(z)
            ax6.plot(salary_correlation['salary_from'], p(salary_correlation['salary_from']), 
                    "r--", alpha=0.8, linewidth=2)
            
            ax6.set_title('Корреляция: зарплата от - до')
            ax6.set_xlabel('Зарплата от (руб.)')
            ax6.set_ylabel('Зарплата до (руб.)')
            
            # Добавляем коэффициент корреляции
            corr = salary_correlation['salary_from'].corr(salary_correlation['salary_to'])
            ax6.text(0.05, 0.95, f'R = {corr:.3f}', transform=ax6.transAxes, 
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))
        else:
            ax6.text(0.5, 0.5, 'Недостаточно данных\nдля корреляционного анализа', 
                    ha='center', va='center', transform=ax6.transAxes, fontsize=12)
            ax6.set_title('Корреляция зарплат (недостаточно данных)')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Расширенный дашборд сохранен: {save_path}")
        
        plt.show()
    
    def export_detailed_report(self, filename: str = None):
        """Экспортирует детальный отчет в JSON"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"detailed_report_{timestamp}.json"
        
        report = {
            'summary_statistics': self.get_summary_statistics(),
            'top_cities': self.get_top_cities().to_dict('records'),
            'top_companies': self.get_top_companies().to_dict('records'),
            'salary_by_city': self.get_salary_by_city().to_dict('records'),
            'salary_by_experience': self.get_salary_by_experience().to_dict('records'),
            'generated_at': datetime.now().isoformat()
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"Детальный отчет сохранен: {filename}")
        return report


def compare_datasets(csv_files: list):
    """
    Сравнивает несколько датасетов вакансий
    
    Args:
        csv_files: Список путей к CSV файлам
    """
    datasets = {}
    
    for file_path in csv_files:
        if os.path.exists(file_path):
            name = os.path.basename(file_path).replace('.csv', '')
            datasets[name] = pd.read_csv(file_path)
    
    if len(datasets) < 2:
        print("Недостаточно файлов для сравнения")
        return
    
    # Создаем сравнительный график
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('Сравнение датасетов вакансий', fontsize=16, fontweight='bold')
    
    # 1. Количество вакансий
    ax1 = axes[0, 0]
    counts = [len(df) for df in datasets.values()]
    ax1.bar(datasets.keys(), counts, color=['skyblue', 'lightcoral', 'lightgreen', 'gold'][:len(datasets)])
    ax1.set_title('Количество вакансий')
    ax1.set_ylabel('Количество')
    
    # 2. Средние зарплаты
    ax2 = axes[0, 1]
    mean_salaries = [df['salary_from'].mean() for df in datasets.values()]
    ax2.bar(datasets.keys(), mean_salaries, color=['skyblue', 'lightcoral', 'lightgreen', 'gold'][:len(datasets)])
    ax2.set_title('Средние зарплаты')
    ax2.set_ylabel('Зарплата (руб.)')
    
    # 3. Количество уникальных компаний
    ax3 = axes[1, 0]
    companies = [df['company'].nunique() for df in datasets.values()]
    ax3.bar(datasets.keys(), companies, color=['skyblue', 'lightcoral', 'lightgreen', 'gold'][:len(datasets)])
    ax3.set_title('Количество уникальных компаний')
    ax3.set_ylabel('Количество')
    
    # 4. Количество городов
    ax4 = axes[1, 1]
    cities = [df['area'].nunique() for df in datasets.values()]
    ax4.bar(datasets.keys(), cities, color=['skyblue', 'lightcoral', 'lightgreen', 'gold'][:len(datasets)])
    ax4.set_title('Количество уникальных городов')
    ax4.set_ylabel('Количество')
    
    plt.tight_layout()
    plt.show()


# Добавляем импорт numpy для корреляционного анализа
import numpy as np
