from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    skill = db.Column(db.String(50))
    difficulty = db.Column(db.String(50))
    prompt = db.Column(db.String(500))
    option_a = db.Column(db.String(200), nullable=True)
    option_b = db.Column(db.String(200), nullable=True)
    option_c = db.Column(db.String(200), nullable=True)
    option_d = db.Column(db.String(200), nullable=True)
    correct = db.Column(db.String(50))  # letters for MCQ or text for input
    qtype = db.Column(db.String(20), default="mcq")  # "mcq" or "input"