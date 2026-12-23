"""Service layer for managing student marks, percentages, grades, and analytics.

Demonstrates:
- Recursion (recursive_total_marks)
- Default and keyword arguments (calculate_grade, passing_percentage=40.0)
- Lambda functions (sorting leaderboards & filtering top performers)
- match-case statements (grade remarks)
- List, set, and dictionary comprehensions
- Built-in functions (len, sum, max, min, round, sorted, all)
"""

from utils.file_handler import append_log, load_json, save_json
from utils.validation import validate_marks, validate_student_id

PERFORMANCE_FILE = "performance.json"

# Immutable tuple of core assessment subjects
CORE_SUBJECTS = (
    "Python Fundamentals",
    "OOP Concepts",
    "Data Structures",
    "Web Basics",
    "Project Lab",
)


def recursive_total_marks(scores: list[float]) -> float:
    """Calculate the sum of a list of subject marks using recursion."""
    if not scores:
        return 0.0
    return scores[0] + recursive_total_marks(scores[1:])


def calculate_percentage(total_marks: float, num_subjects: int, max_per_subject: float = 100.0) -> float:
    """Calculate percentage safely, returning 0.0 if num_subjects is zero."""
    try:
        max_total = num_subjects * max_per_subject
        return round((total_marks / max_total) * 100.0, 2)
    except ZeroDivisionError:
        return 0.0


def calculate_grade(percentage: float, passing_percentage: float = 40.0) -> str:
    """Determine letter grade using if-elif-else and comparison operators."""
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
    elif percentage >= passing_percentage:
        return "D"
    else:
        return "F"


def get_grade_remark(grade: str) -> str:
    """Return a performance remark using Python match-case statement."""
    match grade:
        case "A+":
            return "Outstanding Performance"
        case "A":
            return "Excellent Work"
        case "B+":
            return "Very Good"
        case "B":
            return "Good"
        case "C":
            return "Satisfactory"
        case "D":
            return "Pass - Needs Improvement"
        case "F":
            return "Fail - Retake Required"
        case _:
            return "Not Evaluated"


class PerformanceService:
    """Stores subject-wise marks as {student_id: {subject: score}}."""

    def __init__(self) -> None:
        self.marks: dict[str, dict[str, float]] = {}
        self.load()

    def load(self) -> None:
        """Load student marks from data/performance.json."""
        loaded = load_json(PERFORMANCE_FILE, default={}, expected_type=dict)
        self.marks = {}
        for sid, subjects in loaded.items():
            if isinstance(subjects, dict):
                self.marks[str(sid).upper()] = {
                    str(subj): float(score) for subj, score in subjects.items()
                }

    def save(self) -> bool:
        """Persist marks records to data/performance.json."""
        ordered = {
            sid: dict(subjects) for sid, subjects in sorted(self.marks.items())
        }
        return save_json(PERFORMANCE_FILE, ordered)

    def set_marks(self, student_id: str, subject: str, score: float | str) -> tuple[str, str, float]:
        """Add or update marks for a single subject."""
        sid = validate_student_id(student_id)
        validated_score = validate_marks(score)
        subj_name = " ".join(subject.strip().split())
        student_scores = self.marks.setdefault(sid, {})
        student_scores[subj_name] = validated_score
        self.save()
        append_log(f"Marks updated: {sid} | {subj_name} = {validated_score}")
        return sid, subj_name, validated_score

    def set_bulk_marks(self, student_id: str, subject_scores: dict[str, float | str]) -> dict[str, float]:
        """Validate and save marks for multiple subjects at once."""
        sid = validate_student_id(student_id)
        validated = {
            " ".join(subj.strip().split()): validate_marks(score)
            for subj, score in subject_scores.items()
        }
        self.marks.setdefault(sid, {}).update(validated)
        self.save()
        append_log(f"Bulk marks updated for {sid} ({len(validated)} subjects)")
        return validated

    def get_report(self, student_id: str, passing_mark: float = 40.0) -> dict | None:
        """Compute full performance report for one student."""
        sid = validate_student_id(student_id)
        subject_scores = self.marks.get(sid)
        if not subject_scores:
            return None

        score_values = list(subject_scores.values())
        # Use recursive helper to calculate total marks
        total = round(recursive_total_marks(score_values), 2)
        max_total = len(score_values) * 100
        percentage = calculate_percentage(total, len(score_values))
        grade = calculate_grade(percentage, passing_percentage=passing_mark)
        passed_all = all(score >= passing_mark for score in score_values)
        status = "Pass" if passed_all else "Fail"

        return {
            "student_id": sid,
            "subjects": dict(subject_scores),
            "total": total,
            "max_total": max_total,
            "percentage": percentage,
            "grade": grade,
            "remark": get_grade_remark(grade),
            "status": status,
            "highest_subject": max(subject_scores.items(), key=lambda pair: pair[1]),
            "lowest_subject": min(subject_scores.items(), key=lambda pair: pair[1]),
        }

    def get_leaderboard(self) -> list[dict]:
        """Return all evaluated student reports sorted by percentage descending (lambda)."""
        reports = [
            report
            for sid in self.marks.keys()
            if (report := self.get_report(sid)) is not None
        ]
        return sorted(reports, key=lambda r: r["percentage"], reverse=True)

    def get_subject_averages(self) -> dict[str, float]:
        """Compute average score per subject using set and dictionary comprehensions."""
        all_subjects = {subj for scores in self.marks.values() for subj in scores.keys()}
        averages: dict[str, float] = {}
        for subject in sorted(all_subjects):
            scores = [s[subject] for s in self.marks.values() if subject in s]
            averages[subject] = round(sum(scores) / len(scores), 2) if scores else 0.0
        return averages

    def remove_student_records(self, student_id: str) -> bool:
        """Remove performance data when a student is deleted."""
        sid = validate_student_id(student_id)
        existed = self.marks.pop(sid, None) is not None
        if existed:
            self.save()
            append_log(f"Removed performance records for {sid}", "WARN")
        return existed
