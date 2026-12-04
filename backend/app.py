from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, Student, Grade
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///diary.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
CORS(app)  # разрешаем запросы с GitHub Pages

db.init_app(app)

# ---------- Инициализация БД и тестовых данных ----------
def init_db():
    with app.app_context():
        db.create_all()
        if Student.query.count() == 0:
            students = [
                Student(full_name='Иванов Иван', class_name='9А'),
                Student(full_name='Петрова Анна', class_name='9А'),
                Student(full_name='Сидоров Максим', class_name='9Б'),
                Student(full_name='Козлова Мария', class_name='9Б'),
            ]
            db.session.add_all(students)
            db.session.commit()

            grades = [
                Grade(subject='Математика', value=5, date='2025-01-15', student_id=1),
                Grade(subject='Русский язык', value=4, date='2025-01-16', student_id=1),
                Grade(subject='Физика', value=5, date='2025-01-17', student_id=2),
                Grade(subject='Математика', value=4, date='2025-01-15', student_id=2),
                Grade(subject='История', value=5, date='2025-01-18', student_id=3),
                Grade(subject='Химия', value=3, date='2025-01-19', student_id=3),
                Grade(subject='Математика', value=5, date='2025-01-20', student_id=4),
                Grade(subject='Биология', value=4, date='2025-01-21', student_id=4),
                Grade(subject='Английский язык', value=5, date='2025-01-22', student_id=1),
                Grade(subject='Информатика', value=5, date='2025-01-23', student_id=2),
                Grade(subject='Литература', value=4, date='2025-01-24', student_id=3),
            ]
            db.session.add_all(grades)
            db.session.commit()
            print('База данных инициализирована тестовыми данными.')

# ---------- API: Ученики ----------
@app.route('/api/students', methods=['GET'])
def get_students():
    students = Student.query.all()
    return jsonify([s.to_dict() for s in students])

@app.route('/api/students', methods=['POST'])
def create_student():
    data = request.get_json()
    if not data or not data.get('full_name') or not data.get('class_name'):
        return jsonify({'error': 'Поля full_name и class_name обязательны'}), 400
    student = Student(
        full_name=data['full_name'].strip(),
        class_name=data['class_name'].strip()
    )
    db.session.add(student)
    db.session.commit()
    return jsonify(student.to_dict()), 201

# ---------- API: Оценки (CRUD) ----------
@app.route('/api/grades', methods=['GET'])
def get_grades():
    student_id = request.args.get('student_id', type=int)
    if student_id:
        grades = Grade.query.filter_by(student_id=student_id).all()
    else:
        grades = Grade.query.all()
    return jsonify([g.to_dict() for g in grades])

@app.route('/api/grades/<int:grade_id>', methods=['GET'])
def get_grade(grade_id):
    grade = Grade.query.get_or_404(grade_id)
    return jsonify(grade.to_dict())

@app.route('/api/grades', methods=['POST'])
def create_grade():
    data = request.get_json()
    required = ['subject', 'value', 'date', 'student_id']
    if not data or any(k not in data for k in required):
        return jsonify({'error': f'Обязательные поля: {required}'}), 400
    if not isinstance(data['value'], int) or not (1 <= data['value'] <= 5):
        return jsonify({'error': 'Оценка должна быть целым числом от 1 до 5'}), 400
    if not Student.query.get(data['student_id']):
        return jsonify({'error': 'Ученик с указанным student_id не найден'}), 404

    grade = Grade(
        subject=data['subject'].strip(),
        value=data['value'],
        date=data['date'],
        student_id=data['student_id']
    )
    db.session.add(grade)
    db.session.commit()
    return jsonify(grade.to_dict()), 201

@app.route('/api/grades/<int:grade_id>', methods=['PUT'])
def update_grade(grade_id):
    grade = Grade.query.get_or_404(grade_id)
    data = request.get_json()
    if 'subject' in data:
        grade.subject = data['subject'].strip()
    if 'value' in data:
        if not isinstance(data['value'], int) or not (1 <= data['value'] <= 5):
            return jsonify({'error': 'Оценка должна быть целым числом от 1 до 5'}), 400
        grade.value = data['value']
    if 'date' in data:
        grade.date = data['date']
    if 'student_id' in data:
        if not Student.query.get(data['student_id']):
            return jsonify({'error': 'Ученик не найден'}), 404
        grade.student_id = data['student_id']
    db.session.commit()
    return jsonify(grade.to_dict())

@app.route('/api/grades/<int:grade_id>', methods=['DELETE'])
def delete_grade(grade_id):
    grade = Grade.query.get_or_404(grade_id)
    db.session.delete(grade)
    db.session.commit()
    return jsonify({'message': 'Оценка удалена'}), 200

# ---------- Обработка ошибок сервера ----------
@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Ресурс не найден'}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Внутренняя ошибка сервера'}), 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)