"""Practical Task 8: Functions to calculate student marks, percentage, and grades.

Concepts demonstrated:
- Function definitions, return values, parameters and arguments
- Default and keyword arguments
- Recursion (sum_marks_recursive)
- Lambda functions (sorting subjects by score)
- if-elif-else and match-case statements
"""


def sum_marks_recursive(marks: list[float]) -> float:
    """Recursively compute the total of all marks in the list."""
    if not marks:
        return 0.0
    return marks[0] + sum_marks_recursive(marks[1:])


def calculate_percentage(total: float, subject_count: int, max_per_subject: float = 100.0) -> float:
    """Calculate percentage with a default maximum marks per subject."""
    if subject_count <= 0 or max_per_subject <= 0:
        return 0.0
    return round((total / (subject_count * max_per_subject)) * 100.0, 2)


def assign_grade(percentage: float, pass_threshold: float = 40.0) -> str:
    """Assign a letter grade based on percentage."""
    if percentage >= 90:
        return "A+"
    elif percentage >= 80:
        return "A"
    elif percentage >= 70:
        return "B+"
    elif percentage >= 60:
        return "B"
    elif percentage >= 50:
        return "C"
    elif percentage >= pass_threshold:
        return "D"
    return "F"


def grade_remark(grade: str) -> str:
    """Return a friendly remark using match-case."""
    match grade:
        case "A+":
            return "Outstanding!"
        case "A":
            return "Excellent"
        case "B+" | "B":
            return "Good Job"
        case "C" | "D":
            return "Passed"
        case _:
            return "Needs Improvement"


def main() -> None:
    print("Task 8: Student Marks, Percentage, and Grade Calculator")
    subjects = ("Python", "OOP", "Data Structures", "Web Basics", "Project Lab")
    scores: dict[str, float] = {}

    print("Enter marks out of 100 (press Enter for sample scores):")
    defaults = (92, 85, 78, 88, 94)
    for subject, default_score in zip(subjects, defaults):
        raw = input(f"  {subject} [{default_score}]: ").strip()
        try:
            score = float(raw) if raw else float(default_score)
            if not (0 <= score <= 100):
                raise ValueError("Marks must be between 0 and 100.")
        except ValueError:
            print(f"  [Invalid] Using default score {default_score}.")
            score = float(default_score)
        scores[subject] = score

    total = sum_marks_recursive(list(scores.values()))
    percentage = calculate_percentage(total, subject_count=len(scores), max_per_subject=100.0)
    grade = assign_grade(percentage, pass_threshold=40.0)
    remark = grade_remark(grade)

    print("\n--- Marks Summary ---")
    for subject, score in sorted(scores.items(), key=lambda pair: pair[1], reverse=True):
        print(f"  {subject:<16}: {score:.1f}/100")
    print(f"Total Marks  : {total:.1f} / {len(scores) * 100}")
    print(f"Percentage   : {percentage:.2f}%")
    print(f"Grade        : {grade} ({remark})")


if __name__ == "__main__":
    main()
