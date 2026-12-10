#Eugene Milhizer
#CIS261
#12/09/2026
#Week 10 VIBE CODING 

import json
from pathlib import Path


DATA_FILE = Path(__file__).with_name("students.json")
TEST_FIELDS = ("test_1", "test_2", "test_3")


def calculate_average(scores):
    return sum(scores) / 3


def calculate_grade(average):
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def create_student(student_id, name, scores):
    average = calculate_average(scores)
    return {
        "student_id": student_id,
        "name": name,
        "test_1": float(scores[0]),
        "test_2": float(scores[1]),
        "test_3": float(scores[2]),
        "average": average,
        "grade": calculate_grade(average),
    }


def load_students():
    if not DATA_FILE.exists():
        return {}

    try:
        with DATA_FILE.open(encoding="utf-8") as file:
            records = json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"Could not load {DATA_FILE.name}: {error}") from error

    if not isinstance(records, list):
        raise SystemExit(f"{DATA_FILE.name} must contain a list of student records.")

    students = {}
    for record in records:
        if not isinstance(record, dict):
            raise SystemExit(f"{DATA_FILE.name} contains an invalid student record.")

        # Accept the previous saved-record format and convert it in memory.
        if "scores" in record:
            student_id = str(record.get("id", "")).strip()
            scores = record["scores"]
        else:
            student_id = record.get("student_id")
            scores = [record.get(field) for field in TEST_FIELDS]

        name = record.get("name")
        if (
            not isinstance(student_id, str)
            or not student_id
            or not isinstance(name, str)
            or not name.strip()
            or not isinstance(scores, list)
            or len(scores) != 3
            or any(
                isinstance(score, bool)
                or not isinstance(score, (int, float))
                or not 0 <= score <= 100
                for score in scores
            )
            or student_id in students
        ):
            raise SystemExit(f"{DATA_FILE.name} contains an invalid student record.")

        students[student_id] = create_student(student_id, name, scores)
    return students


def save_students(students):
    records = [student for _, student in sorted(students.items())]
    try:
        with DATA_FILE.open("w", encoding="utf-8") as file:
            json.dump(records, file, indent=2)
    except OSError as error:
        raise SystemExit(f"Could not save student records: {error}") from error


def read_score(test_number):
    while True:
        entry = input(f"Enter Test {test_number} score (0-100): ").strip()
        try:
            score = float(entry)
        except ValueError:
            print("Please enter a number.")
            continue
        if 0 <= score <= 100:
            return score
        print("Score must be between 0 and 100.")


def read_scores():
    return [read_score(test_number) for test_number in range(1, 4)]


def choose_student(students):
    if not students:
        print("No student records found.")
        return None

    student_id = input("Enter student ID: ").strip()
    if student_id not in students:
        print("Student ID not found.")
        return None
    return student_id


def add_student(students):
    name: str = input("Enter student name: ").strip()
    if not name:
        print("Student name cannot be empty.")
        return

    student_id = input("Enter student ID: ").strip()
    if not student_id:
        print("Student ID cannot be empty.")
        return
    if student_id in students:
        print("That student ID is already in use.")
        return

    students[student_id] = create_student(student_id, name, read_scores())
    save_students(students)
    print(f"Added {name} with student ID {student_id}.")


def display_student(student_id, student):
    print(
        f"{student_id:<16} {student['name']:<24} "
        f"{student['test_1']:>7.2f} {student['test_2']:>7.2f} "
        f"{student['test_3']:>7.2f} {student['average']:>8.2f} "
        f"{student['grade']:>6}"
    )


def list_students(students):
    if not students:
        print("No student records found.")
        return

    print(
        f"{'Student ID':<16} {'Name':<24} {'Test 1':>7} {'Test 2':>7} "
        f"{'Test 3':>7} {'Average':>8} {'Grade':>6}"
    )
    print("-" * 83)
    for student_id, student in sorted(students.items()):
        display_student(student_id, student)


def show_student(students):
    student_id = choose_student(students)
    if student_id is not None:
        print(
            f"{'Student ID':<16} {'Name':<24} {'Test 1':>7} {'Test 2':>7} "
            f"{'Test 3':>7} {'Average':>8} {'Grade':>6}"
        )
        print("-" * 83)
        display_student(student_id, students[student_id])


def update_scores(students):
    student_id = choose_student(students)
    if student_id is None:
        return
    student = students[student_id]
    current_scores = ", ".join(
        f"Test {number}: {student[field]:g}"
        for number, field in enumerate(TEST_FIELDS, start=1)
    )
    print(f"Current scores: {current_scores}")
    students[student_id] = create_student(student_id, student["name"], read_scores())
    save_students(students)
    print(f"Updated scores for {student['name']}.")


def delete_student(students):
    student_id = choose_student(students)
    if student_id is None:
        return
    student = students[student_id]
    confirmation = input(f"Delete {student['name']}? (y/n): ").strip().lower()
    if confirmation == "y":
        del students[student_id]
        save_students(students)
        print("Student record deleted.")


def main():
    students = load_students()
    actions = {
        "1": ("Add a student", lambda: add_student(students)),
        "2": ("View all students", lambda: list_students(students)),
        "3": ("View one student", lambda: show_student(students)),
        "4": ("Update test scores", lambda: update_scores(students)),
        "5": ("Delete a student", lambda: delete_student(students)),
    }

    while True:
        print("\nStudent Records")
        for option, (label, _) in actions.items():
            print(f"{option}. {label}")
        print("6. Exit")

        choice = input("Choose an option: ").strip()
        if choice == "6":
            print("Goodbye.")
            break
        action = actions.get(choice)
        if action is None:
            print("Please choose an option from 1 to 6.")
        else:
            action[1]()


if __name__ == "__main__":
    main()
