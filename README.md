# Knowledge Base — База знаний технической поддержки

Веб-приложение для хранения и поиска информации о ПО, ошибках и решениях.

## Стек технологий

- **Backend:** Python 3.10+ / Flask
- **Database:** SQLite + FTS5 (полнотекстовый поиск)
- **Frontend:** HTML/CSS/JavaScript

## Возможности

- 🔍 Полнотекстовый поиск
- 📁 Категории с подкатегориями
- 🏷️ Система тегов (4 типа)
- 👤 Роли: admin / user
- 🔗 Связи между статьями

## Установка

```bash
# Клонирование
git clone https://github.com/repetitorbel-ux/knowledge-base.git
cd knowledge-base

# Виртуальное окружение
python -m venv venv
venv\Scripts\activate  # Windows

# Зависимости
pip install -r requirements.txt

# Запуск
python run.py
```

## Структура проекта

```
knowledge-base/
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── routes/
│   ├── templates/
│   └── static/
├── scripts/
├── config.py
├── requirements.txt
└── run.py
```

## Лицензия

MIT
