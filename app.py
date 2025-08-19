from flask import Flask, request
from flask_restful import Resource, Api
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///students.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
api = Api(app)


# --------------------
# Model
# --------------------
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    roll = db.Column(db.String(50), unique=True, nullable=False)
    grade = db.Column(db.String(1), nullable=False)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "roll": self.roll, "grade": self.grade}


# --------------------
# Init DB with sample
# --------------------
def create_db_with_samples():
    db.create_all()
    if Student.query.first() is None:
        samples = [
            Student(name="Arun", roll="101", grade="A"),
            Student(name="Meena", roll="102", grade="B"),
            Student(name="Karthik", roll="103", grade="C"),
        ]
        db.session.bulk_save_objects(samples)
        db.session.commit()


# --------------------
# Helpers
# --------------------
VALID_GRADES = ["A", "B", "C", "D"]


def validate_grade(grade):
    return grade in VALID_GRADES


# --------------------
# Resources
# --------------------
class StudentListResource(Resource):
    def get(self):
        students = Student.query.all()
        return {"status": 200, "data": [s.to_dict() for s in students]}, 200

    def post(self):
        data = request.get_json()
        if not data or not data.get("name") or not data.get("roll") or not data.get("grade"):
            return {"status": 400, "message": "Fields 'name', 'roll', 'grade' are required"}, 400

        if not validate_grade(data["grade"]):
            return {"status": 400, "message": "Grade must be A, B, C, or D"}, 400

        new_student = Student(name=data["name"], roll=data["roll"], grade=data["grade"])
        db.session.add(new_student)
        db.session.commit()
        return {"status": 201, "message": "Student created", "data": new_student.to_dict()}, 201


class StudentResource(Resource):
    def get(self, id):
        student = Student.query.get(id)
        if not student:
            return {"status": 404, "message": "Student not found"}, 404
        return {"status": 200, "data": student.to_dict()}, 200

    def put(self, id):
        student = Student.query.get(id)
        if not student:
            return {"status": 404, "message": "Student not found"}, 404

        data = request.get_json()
        if "name" in data:
            student.name = data["name"]
        if "roll" in data:
            student.roll = data["roll"]
        if "grade" in data:
            if not validate_grade(data["grade"]):
                return {"status": 400, "message": "Grade must be A, B, C, or D"}, 400
            student.grade = data["grade"]

        db.session.commit()
        return {"status": 200, "message": "Student updated", "data": student.to_dict()}, 200

    def delete(self, id):
        student = Student.query.get(id)
        if not student:
            return {"status": 404, "message": "Student not found"}, 404

        db.session.delete(student)
        db.session.commit()
        return {"status": 200, "message": "Student deleted"}, 200


# --------------------
# Home Route
# --------------------
@app.route("/")
def home():
    return {
        "status": 200,
        "message": "🎓 Welcome to Student Record API",
        "endpoints": {
            "GET /students": "List all students",
            "POST /students": "Create student",
            "GET /students/<id>": "Fetch single student",
            "PUT /students/<id>": "Update student",
            "DELETE /students/<id>": "Delete student"
        }
    }


# Register resources
api.add_resource(StudentListResource, "/students")
api.add_resource(StudentResource, "/students/<int:id>")


if __name__ == "__main__":
    with app.app_context():
        create_db_with_samples()
    app.run(debug=True)
