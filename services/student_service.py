"""Service layer for managing student records with JSON persistence.

Demonstrates:
- Custom iterator class (StudentIterator with __iter__ and __next__)
- Generator function (yield_by_course using yield)
- Dictionary CRUD operations
- Set and dictionary comprehensions
- Lambda sorting
- Custom exception handling
"""

from typing import Iterator

from models.student import Student
from utils.exceptions import DuplicateIDError, RecordNotFoundError, ValidationError
from utils.file_handler import append_log, load_json, save_json
from utils.validation import validate_age, validate_student_id

STUDENTS_FILE = "students.json"


class StudentIterator:
    """Custom iterator to traverse Student objects ordered by student_id."""

    def __init__(self, students: list[Student]) -> None:
        self._students = sorted(students, key=lambda s: s.student_id)
        self._index = 0

    def __iter__(self) -> "StudentIterator":
        return self

    def __next__(self) -> Student:
        if self._index >= len(self._students):
            raise StopIteration
        current = self._students[self._index]
        self._index += 1
        return current


class StudentService:
    """Handles CRUD operations, search, filtering, and persistence for students."""

    def __init__(self) -> None:
        self.students: dict[str, Student] = {}
        self.load()

    def load(self) -> None:
        """Load student records from data/students.json."""
        self.students.clear()
        raw_records = load_json(STUDENTS_FILE, default=[], expected_type=list)
        for item in raw_records:
            try:
                student = Student.from_dict(item)
            except (KeyError, TypeError, ValueError, ValidationError) as error:
                append_log(f"Skipped invalid student entry during load: {error}", "WARN")
                continue
            self.students[student.student_id] = student

    def save(self) -> bool:
        """Persist all student records to data/students.json."""
        ordered = [s.to_dict() for s in sorted(self.students.values(), key=lambda stu: stu.student_id)]
        return save_json(STUDENTS_FILE, ordered)

    def generate_next_id(self) -> str:
        """Suggest the next unique student ID based on existing IDs."""
        if not self.students:
            return "STU001"
        numbers = [int(sid[3:]) for sid in self.students.keys() if sid[3:].isdigit()]
        next_num = max(numbers, default=0) + 1
        return f"STU{next_num:03d}"

    def register_student(
        self,
        student_id: str,
        full_name: str,
        age: int,
        email: str,
        phone: str,
        course: str,
        year: int = 1,
    ) -> Student:
        """Register a new student while preventing duplicate IDs."""
        normalized_id = validate_student_id(student_id)
        if normalized_id in self.students:
            raise DuplicateIDError(f"Student ID '{normalized_id}' already exists.")

        student = Student(
            student_id=normalized_id,
            full_name=full_name,
            age=age,
            email=email,
            phone=phone,
            course=course,
            year=year,
        )
        self.students[normalized_id] = student
        self.save()
        append_log(f"Registered student {student.student_id} - {student.full_name} ({student.course})")
        return student

    def get_student(self, student_id: str) -> Student:
        """Find and return a single student by ID, raising RecordNotFoundError if absent."""
        normalized_id = validate_student_id(student_id)
        student = self.students.get(normalized_id)
        if student is None:
            raise RecordNotFoundError(f"No student found with ID '{normalized_id}'.")
        return student

    def get_all_students(self) -> list[Student]:
        """Return all students sorted by ID using our custom StudentIterator."""
        return [student for student in StudentIterator(list(self.students.values()))]

    def search_by_name(self, keyword: str) -> list[Student]:
        """Return students whose name contains the keyword (case-insensitive list comprehension)."""
        term = keyword.strip().lower()
        return [s for s in self.get_all_students() if term in s.full_name.lower()]

    def iter_by_course(self, course_name: str) -> Iterator[Student]:
        """Generator yielding students enrolled in a given course."""
        target = course_name.strip().lower()
        for student in self.get_all_students():
            if target in student.course.lower():
                yield student

    def update_student(self, student_id: str, **updates) -> Student:
        """Update allowed fields on an existing student using keyword arguments."""
        student = self.get_student(student_id)
        if updates.get("full_name") is not None:
            student.full_name = updates["full_name"]
        if updates.get("age") is not None:
            student.age = validate_age(updates["age"])
        if updates.get("email") is not None:
            student.email = updates["email"]
        if updates.get("phone") is not None:
            student.phone = updates["phone"]
        if updates.get("course") is not None:
            student.course = updates["course"].strip()
        if updates.get("year") is not None:
            student.year = int(updates["year"])

        self.save()
        append_log(f"Updated student {student.student_id} - {student.full_name}")
        return student

    def delete_student(self, student_id: str) -> Student:
        """Remove a student record and save changes."""
        normalized_id = validate_student_id(student_id)
        removed = self.students.pop(normalized_id, None)
        if removed is None:
            raise RecordNotFoundError(f"No student found with ID '{normalized_id}'.")
        self.save()
        append_log(f"Deleted student {removed.student_id} - {removed.full_name}", "WARN")
        return removed

    def get_unique_courses(self) -> set[str]:
        """Return unique courses using a set comprehension."""
        return {student.course for student in self.students.values()}

    def get_course_distribution(self) -> dict[str, int]:
        """Return student count per course using a dictionary comprehension."""
        courses = sorted(self.get_unique_courses())
        return {
            course: sum(1 for s in self.students.values() if s.course == course)
            for course in courses
        }

    def get_student_ids(self) -> set[str]:
        """Return the set of all registered student IDs."""
        return set(self.students.keys())
