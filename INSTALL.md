# 📦 Установка зависимостей

## Требования

- Python 3.7 или выше
- pip (менеджер пакетов Python)

## Установка

### 1. Проверьте версию Python

```bash
python --version
```

### 2. Установите зависимости

```bash
pip install -r requirements.txt
```

### 3. Альтернативная установка (если requirements.txt не работает)

```bash
pip install requests pandas matplotlib seaborn numpy
```

## Проверка установки

Создайте файл `test_imports.py`:

```python
try:
    import requests
    print("✅ requests установлен")
except ImportError:
    print("❌ requests не установлен")

try:
    import pandas
    print("✅ pandas установлен")
except ImportError:
    print("❌ pandas не установлен")

try:
    import matplotlib
    print("✅ matplotlib установлен")
except ImportError:
    print("❌ matplotlib не установлен")

try:
    import seaborn
    print("✅ seaborn установлен")
except ImportError:
    print("❌ seaborn не установлен")

print("🎉 Все зависимости готовы!")
```

Запустите:

```bash
python test_imports.py
```

## Решение проблем

### Ошибка "pip не найден"

```bash
# Windows
python -m pip install -r requirements.txt

# Linux/Mac
python3 -m pip install -r requirements.txt
```

### Ошибка прав доступа

```bash
pip install --user -r requirements.txt
```

### Виртуальное окружение (рекомендуется)

```bash
# Создание виртуального окружения
python -m venv hh_parser_env

# Активация (Windows)
hh_parser_env\Scripts\activate

# Активация (Linux/Mac)
source hh_parser_env/bin/activate

# Установка зависимостей
pip install -r requirements.txt
```

## Версии пакетов

Рекомендуемые версии:
- requests >= 2.28.0
- pandas >= 1.5.0
- matplotlib >= 3.6.0
- seaborn >= 0.12.0
- numpy >= 1.21.0
