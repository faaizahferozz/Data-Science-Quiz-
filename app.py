from flask import Flask, render_template, request, jsonify, session
from models import db, Question
import random

def create_app(db_path="sqlite:///quiz.db"):
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = db_path
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.secret_key = "dev-secret-key-change-this"
    db.init_app(app)

    @app.route("/")
    def index():
        skills = [row[0] for row in db.session.query(Question.skill).distinct().all()]
        return render_template("index.html", skills=skills)

    @app.route("/quiz")
    def quiz_page():
        skill = request.args.get("skill")
        username = request.args.get("username")
        if not skill or not username:
            return "Skill and username required", 400
        session["username"] = username
        return render_template("quiz.html", skill=skill, username=username)

    @app.route("/api/get_quiz")
    def get_quiz():
        skill = request.args.get("skill")
        if not skill:
            return jsonify({"error": "skill required"}), 400

        qs = Question.query.filter_by(skill=skill).all()
        if len(qs) < 15:
            return jsonify({"error": "not enough questions for this skill"}), 400

        chosen = random.sample(qs, 15)
        payload = []
        session.setdefault("answers_map", {})

        for q in chosen:
            if getattr(q, "qtype", "mcq") == "input":
                payload.append({
                    "id": q.id,
                    "prompt": q.prompt,
                    "type": "input"
                })
                session["answers_map"][str(q.id)] = q.correct.strip().lower()
            else:
                opts = [
                    ("A", q.option_a),
                    ("B", q.option_b),
                    ("C", q.option_c),
                    ("D", q.option_d)
                ]
                correct_text = {"A": q.option_a, "B": q.option_b, "C": q.option_c, "D": q.option_d}[q.correct]
                new_correct = None
                options_for_client = []
                for label, text in opts:
                    options_for_client.append({"label": label, "text": text})
                    if text == correct_text:
                        new_correct = label

                payload.append({
                    "id": q.id,
                    "prompt": q.prompt,
                    "type": "mcq",
                    "options": options_for_client
                })
                session["answers_map"][str(q.id)] = new_correct

        session.modified = True
        return jsonify({"questions": payload})

    @app.route("/api/submit", methods=["POST"])
    def submit():
        data = request.get_json()
        answers = data.get("answers", {})
        answers_map = session.get("answers_map", {})
        score = 0
        details = []

        for qid, user_answer in answers.items():
            correct = answers_map.get(str(qid))
            # Determine if input or mcq
            if isinstance(correct, str) and correct.isalpha() == False:
                # input type
                is_correct = (str(user_answer).strip().lower() == str(correct).strip().lower())
            else:
                is_correct = (user_answer == correct)

            if is_correct:
                score += 1
            details.append({
                "id": qid,
                "picked": user_answer,
                "correct": correct,
                "correct_bool": is_correct
            })

        session.pop("answers_map", None)
        return jsonify({"score": score, "total": len(details), "details": details})

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)