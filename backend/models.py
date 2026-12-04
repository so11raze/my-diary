from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Student(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    class_name = db.Column(db.String(20), nullable=False)

    grades = db.relationship('Grade', backref='student', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'full_name': self.full_name,
            'class_name': self.class_name
        }

class Grade(db.Model):
    __tablename__ = 'grades'
    id = db.Column(db.Integer, primary_key=True)
    subject = db.Column(db.String(50), nullable=False)
    value = db.Column(db.Integer, nullable=False)
    date = db.Column(db.String(10), nullable=False)  # YYYY-MM-DD
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'subject': self.subject,
            'value': self.value,
            'date': self.date,
            'student_id': self.student_id,
            'student_name': self.student.full_name if self.student else None
        }