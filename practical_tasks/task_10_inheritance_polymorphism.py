"""Practical Task 10: Demonstrate inheritance and polymorphism.

Concepts demonstrated:
- Abstraction (ABC and @abstractmethod)
- Single and hierarchical inheritance (Student & Mentor inherit from Person)
- Method overriding (get_role and introduce)
- Polymorphism (calling the same interface on different object types)
"""

from abc import ABC, abstractmethod


class Person(ABC):
    """Abstract parent class shared by all people in the academy."""

    def __init__(self, name: str, email: str) -> None:
        self.name = name
        self.email = email

    @abstractmethod
    def get_role(self) -> str:
        pass

    def introduce(self) -> str:
        return f"Hello, I am {self.name} ({self.get_role()})."


class Student(Person):
    """Child class representing a learner."""

    def __init__(self, name: str, email: str, student_id: str, course: str) -> None:
        super().__init__(name, email)
        self.student_id = student_id
        self.course = course

    def get_role(self) -> str:
        return "Student"

    def introduce(self) -> str:
        return f"[{self.student_id}] I am {self.name}, studying {self.course}."


class Mentor(Person):
    """Child class representing an internship mentor."""

    def __init__(self, name: str, email: str, domain: str, experience_years: int) -> None:
        super().__init__(name, email)
        self.domain = domain
        self.experience_years = experience_years

    def get_role(self) -> str:
        return "Mentor"

    def introduce(self) -> str:
        return f"[Mentor] I am {self.name}, specializing in {self.domain} ({self.experience_years} yrs exp)."


class PaidIntern(Student):
    """Multilevel inheritance: PaidIntern extends Student."""

    def __init__(self, name: str, email: str, student_id: str, course: str, stipend: float) -> None:
        super().__init__(name, email, student_id, course)
        self.stipend = stipend

    def get_role(self) -> str:
        return "Paid Intern"

    def introduce(self) -> str:
        return f"[{self.student_id}] I am {self.name}, a Paid Intern earning INR {self.stipend:,.0f}/month."


def print_introductions(members: list[Person]) -> None:
    """Polymorphic function: works identically on any Person subclass."""
    for member in members:
        print(f"  Role: {member.get_role():<12} -> {member.introduce()}")


def main() -> None:
    print("Task 10: Inheritance and Polymorphism Demonstration\n")
    team: list[Person] = [
        Student("Aarav Kulkarni", "aarav@example.com", "STU001", "Full Stack Development"),
        Mentor("Vikram Sharma", "vikram@example.com", "Python & Backend", 7),
        PaidIntern("Priya Deshmukh", "priya@example.com", "STU002", "Python Programming", 8000),
    ]
    print_introductions(team)


if __name__ == "__main__":
    main()
