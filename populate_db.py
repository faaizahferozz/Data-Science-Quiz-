import os
import json
from models import db, Question
from app import create_app

def load_questions(skill):
    filename_map = {
        "Excel": "excel.json",
        "SQL": "sql.json",
        "Python-NumPy": "python_numpy.json",
        "Pandas": "pandas.json",
        "Tableau": "tableau.json",
    }
    path = os.path.join("questions", filename_map[skill])
    with open(path, "r") as f:
        return json.load(f)

def populate(app):
    SKILLS = ["Excel", "SQL", "Python-NumPy", "Pandas", "Tableau"]
    with app.app_context():
        db.create_all()  # create tables if missing
        for skill in SKILLS:
            questions = load_questions(skill)
            for q in questions:
                # input questions may not have option_a..d
                question = Question(
                    skill=skill,
                    difficulty="intermediate-advanced",
                    prompt=q.get("prompt"),
                    option_a=q.get("option_a"),
                    option_b=q.get("option_b"),
                    option_c=q.get("option_c"),
                    option_d=q.get("option_d"),
                    correct=q.get("correct"),
                    qtype=q.get("type", "mcq")  # store type in DB
                )
                db.session.add(question)
        db.session.commit()
        print("Database populated with questions.")

if __name__ == "__main__":
    app = create_app()
    populate(app)