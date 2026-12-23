"""Practical Task 9: Implement a Student class with appropriate attributes and methods.

Concepts demonstrated:
- Class and object creation
- Constructor (__init__)
- Class variable vs instance variables
- Encapsulation with private attribute and @property
- Methods for updating marks, computing average/grade, and displaying info
"""


class Student:
    """Represents a student and manages their basic subject marks."""

    institution = "DevTech IT Solution"
    student_count = 0

    def __init__(self, student_id: str, name: str, course: str, email: str) -> None:
        self.student_id = student_id.upper()
        self.name = name.title()
        self.course = course
        self._email = email.lower()
        self.__marks: dict[str, float] = {}
        Student.student_count += 1

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, new_email: str) -> None:
        if "@" not in new_email:
            raise ValueError("Email must contain '@'.")
        self._email = new_email.lower()

    def add_mark(self, subject: str, score: float) -> None:
        """Record marks for a subject after range validation."""
        if not (0 <= score <= 100):
            raise ValueError("Marks must be between 0 and 100.")
        self.__marks[subject] = float(score)

    def calculate_average(self) -> float:
        """Return average marks across recorded subjects."""
        if not self.__marks:
            return 0.0
        return round(sum(self.__marks.values()) / len(self.__marks), 2)

    def get_grade(self) -> str:
        """Compute letter grade from average marks."""
        avg = self.calculate_average()
        if avg >= 85:
            return "A"
        elif avg >= 70:
            return "B"
        elif avg >= 50:
            return "C"
        elif avg >= 40:
            return "D"
        return "F"

    def display_details(self) -> None:
        """Print formatted details for this Student instance."""
        print(f"\n[{Student.institution}] Student Card")
        print(f"  ID      : {self.student_id}")
        print(f"  Name    : {self.name}")
        print(f"  Course  : {self.course}")
        print(f"  Email   : {self.email}")
        print(f"  Marks   : {self.__marks}")
        print(f"  Average : {self.calculate_average():.2f}% | Grade: {self.get_grade()}")


def main() -> None:
    print("Task 9: Student Class Implementation")
    s1 = Student("STU001", "aarav kulkarni", "Full Stack Development", "aarav@example.com")
    s1.add_mark("Python", 91)
    s1.add_mark("OOP", 86)
    s1.add_mark("SQL", 89)

    s2 = Student("STU002", "priya deshmukh", "Data Science", "priya@example.com")
    s2.add_mark("Python", 76)
    s2.add_mark("Statistics", 82)

    s1.display_details()
    s2.display_details()
    print(f"\nTotal Student objects created (class variable): {Student.student_count}")


if __name__ == "__main__":
    main()
