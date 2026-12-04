# Электронный дневник

## Описание проекта
Full-Stack веб-приложение для учёта успеваемости учеников. Позволяет просматривать список учеников и вести журнал оценок с полным CRUD-функционалом.

## Используемые технологии
- HTML5, CSS3, JavaScript (Fetch API)
- Python 3, Flask, Flask-SQLAlchemy, Flask-CORS
- SQLite
- Git, GitHub, GitHub Pages

## Функциональные возможности
- Просмотр списка учеников
- Добавление оценок (предмет, оценка 1–5, дата, ученик)
- Редактирование оценок
- Удаление оценок
- Фильтрация оценок по ученику
- Валидация на клиенте и сервере
- Обработка ошибок API

## Структура базы данных
- **students** (id, full_name, class_name)
- **grades** (id, subject, value, date, student_id → students.id)
- Тестовые данные: 4 ученика + 11 оценок = 15 записей

## Запуск проекта (локально)

### Backend
```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
# source venv/bin/activate
pip install -r requirements.txt
python app.py