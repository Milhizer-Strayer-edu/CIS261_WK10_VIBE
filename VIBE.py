#Eugene Milhizer
#CIS261
#12/13/2026
#Week 10 VIBE CODING 

print("Hello World")

import math
import sys
from pathlib import Path


DATA_FILE = Path(__file__).with_name("student_g rades.txt")
TEST_FIELDS = ("test1", "test2", "test3")


def calculate_average(scores):
    return sum(scores) / len(scores)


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
    scores = [float(score) for score in scores]
    average = calculate_average(scores)
    return {
        "name": name,
        "id": student_id,
        "test1": scores[0],
        "test2": scores[1],
        "test3": scores[2],
        "average": average,
        "grade": calculate_grade(average),
    }


def load_students():
    try:
        file = DATA_FILE.open(encoding="utf-8")
    except FileNotFoundError:
        return []
    except OSError as error:
        raise SystemExit(f"Could not load {DATA_FILE.name}: {error}") from error

    try:
        with file:
            lines = file.readlines()
    except (OSError, UnicodeError) as error:
        raise SystemExit(f"Could not load {DATA_FILE.name}: {error}") from error

    students = []
    student_ids = set()
    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue

        fields = line.rstrip("\r\n").split("|")
        if len(fields) != 7:
            raise SystemExit(
                f"{DATA_FILE.name}, line {line_number}: expected 7 pipe-delimited fields."
            )

        name, student_id = fields[0].strip(), fields[1].strip()
        try:
            scores = [float(value) for value in fields[2:5]]
            saved_average = float(fields[5])
        except ValueError as error:
            raise SystemExit(
                f"{DATA_FILE.name}, line {line_number}: scores and average must be numbers."
            ) from error
        saved_grade = fields[6].strip()

        if (
            not name
            or not student_id
            or student_id in student_ids
            or any(not math.isfinite(score) or not 0 <= score <= 100 for score in scores)
            or not math.isfinite(saved_average)
            or saved_grade not in {"A", "B", "C", "D", "F"}
        ):
            raise SystemExit(
                f"{DATA_FILE.name}, line {line_number}: invalid student record."
            )

        student = create_student(student_id, name, scores)
        if (
            f"{saved_average:.2f}" != f"{student['average']:.2f}"
            or saved_grade != student["grade"]
        ):
            raise SystemExit(
                f"{DATA_FILE.name}, line {line_number}: average or grade does not match scores."
            )
        students.append(student)
        student_ids.add(student_id)
    return students


def save_students(students):
    try:
        with DATA_FILE.open("w", encoding="utf-8") as file:
            for student in students:
                scores = "|".join(f"{student[field]:.2f}" for field in TEST_FIELDS)
                file.write(
                    f"{student['name']}|{student['id']}|{scores}|"
                    f"{student['average']:.2f}|{student['grade']}\n"
                )
    except (OSError, UnicodeError) as error:
        raise SystemExit(f"Could not save student records: {error}") from error


def read_score(test_number):
    while True:
        entry = input(f"Enter Test {test_number} score (0-100): ").strip()
        try:
            score = float(entry)
        except ValueError:
            print("Please enter a number.")
            continue
        if math.isfinite(score) and 0 <= score <= 100:
            return score
        print("Score must be a number between 0 and 100.")


def read_scores():
    return [read_score(test_number) for test_number in range(1, 4)]


def add_student(students):
    name = input("Enter student name: ").strip()
    if not name or "|" in name:
        print("Enter a name that is not empty and does not contain '|'.")
        return

    student_id = input("Enter student ID: ").strip()
    if not student_id or "|" in student_id:
        print("Enter an ID that is not empty and does not contain '|'.")
        return
    if any(student["id"] == student_id for student in students):
        print("That student ID is already in use.")
        return

    students.append(create_student(student_id, name, read_scores()))
    save_students(students)
    print(f"Added {name} with student ID {student_id}.")


def display_student(student):
    print(
        f"{student['id']:<16} {student['name']:<24} "
        f"{student['test1']:>7.2f} {student['test2']:>7.2f} "
        f"{student['test3']:>7.2f} {student['average']:>8.2f} "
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
    for student in sorted(students, key=lambda record: record["id"]):
        display_student(student)


def display_class_statistics(students):
    if not students:
        print("No student records available for class statistics.")
        return

    highest = max(students, key=lambda student: student["average"])
    lowest = min(students, key=lambda student: student["average"])
    class_average = sum(student["average"] for student in students) / len(students)
    print(
        f"Highest average: {highest['name']} ({highest['id']}) - "
        f"{highest['average']:.2f}"
    )
    print(
        f"Lowest average:  {lowest['name']} ({lowest['id']}) - "
        f"{lowest['average']:.2f}"
    )
    print(f"Class average: {class_average:.2f}")


def search_student_by_name(students):
    if not students:
        print("No student records found.")
        return

    search_name = input("Enter student name to search: ").strip().casefold()
    if not search_name:
        print("Student name cannot be empty.")
        return

    matches = [
        student
        for student in students
        if search_name in student["name"].casefold()
    ]
    if not matches:
        print("No matching students found.")
        return

    print(
        f"{'Student ID':<16} {'Name':<24} {'Test 1':>7} {'Test 2':>7} "
        f"{'Test 3':>7} {'Average':>8} {'Grade':>6}"
    )
    print("-" * 83)
    for student in sorted(matches, key=lambda record: record["id"]):
        display_student(student)


def read_menu_choice():
    if not sys.stdin.isatty():
        return input("Choose an option (or type ESC to exit): ").strip()

    if sys.platform == "win32":
        import msvcrt

        key = msvcrt.getwch()
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setcbreak(file_descriptor)
            key = sys.stdin.read(1)
        finally:
            termios.tcsetattr(
                file_descriptor, termios.TCSADRAIN, previous_settings
            )

    if key == "\x1b":
        print("ESC")
    else:
        print(key)
    return key


def main():
    students = load_students()
    actions = {
        "1": ("Add a student", lambda: add_student(students)),
        "2": ("View all students", lambda: list_students(students)),
        "3": ("Class statistics", lambda: display_class_statistics(students)),
        "4": ("Search by student name", lambda: search_student_by_name(students)),
    }

    while True:
        print("\nStudent Grade Calculator")
        for option, (label, _) in actions.items():
            print(f"{option}. {label}")
        print("Press ESC to exit.")

        choice = read_menu_choice().strip()
        if choice == "\x1b" or choice.casefold() == "esc":
            print("Goodbye.")
            break
        action = actions.get(choice)
        if action is None:
            print("Please choose an option from 1 to 4, or press ESC to exit.")
        else:
            action[1]()


if __name__ == "__main__":
    main()

