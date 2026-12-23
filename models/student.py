"""Object-Oriented models for people in the Student & Internship Management System.

Demonstrates:
- Abstraction (ABC and @abstractmethod)
- Inheritance (Student and Mentor inherit from Person)
- Encapsulation (protected _email and private __phone with @property setters)
- Class variables vs instance variables
- Constructors (__init__)
- Method overriding and polymorphism (get_role, display_info, __str__)
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any

from utils.validation import validate_age, validate_email, validate_name, validate_phone, validate_student_id

# Tuple of supported academic courses (immutable constant)
VALID_COURSES = (
    "Full Stack Development",
    "Python Programming",
    "Data Science",
    "Web Development",
    "Cloud Computing",
)


class Person(ABC):
    """Abstract base class representing a person in the institute."""

    institution_name = "DevTech IT Solution"

    def __init__(self, full_name: str, email: str, phone: str) -> None:
        self.full_name = validate_name(full_name, "Full Name")
        # Protected and private attributes demonstrate encapsulation
        self._email = validate_email(email)
        self.__phone = validate_phone(phone)

    @property
    def email(self) -> str:
        """Read-only access to the validated email address."""
        return self._email

    @email.setter
    def email(self, new_email: str) -> None:
        self._email = validate_email(new_email)

    @property
    def phone(self) -> str:
        """Read-only access to the encapsulated private phone number."""
        return self.__phone

    @phone.setter
    def phone(self, new_phone: str) -> None:
        self.__phone = validate_phone(new_phone)

    @abstractmethod
    def get_role(self) -> str:
        """Return the person's role in the system."""
        pass

    @abstractmethod
    def display_info(self) -> str:
        """Return a formatted multi-line summary of the person's details."""
        pass

    def __str__(self) -> str:
        return f"{self.get_role()}: {self.full_name} ({self._email})"


class Student(Person):
    """Represents a registered student with academic and contact details."""

    # Class variable shared across all Student instances
    total_students_created = 0

    def __init__(
        self,
        student_id: str,
        full_name: str,
        age: int,
        email: str,
        phone: str,
        course: str,
        year: int = 1,
        registered_on: str | None = None,
    ) -> None:
        super().__init__(full_name=full_name, email=email, phone=phone)
        self.student_id = validate_student_id(student_id)
        self.age = validate_age(age)
        self.course = course.strip()
        self.year = int(year)
        self.registered_on = registered_on or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        Student.total_students_created += 1

    def get_role(self) -> str:
        """Override abstract method from Person."""
        return "Student"

    def display_info(self) -> str:
        """Override abstract method to format student details cleanly."""
        return (
            f"  Student ID   : {self.student_id}\n"
            f"  Name         : {self.full_name}\n"
            f"  Age          : {self.age}\n"
            f"  Email        : {self.email}\n"
            f"  Phone        : {self.phone}\n"
            f"  Course       : {self.course}\n"
            f"  Year         : {self.year}\n"
            f"  Registered On: {self.registered_on}"
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize the Student object into a JSON-compatible dictionary."""
        return {
            "student_id": self.student_id,
            "full_name": self.full_name,
            "age": self.age,
            "email": self.email,
            "phone": self.phone,
            "course": self.course,
            "year": self.year,
            "registered_on": self.registered_on,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Student":
        """Create a Student object from a dictionary loaded from JSON."""
        return cls(
            student_id=data["student_id"],
            full_name=data["full_name"],
            age=data["age"],
            email=data["email"],
            phone=data["phone"],
            course=data["course"],
            year=data.get("year", 1),
            registered_on=data.get("registered_on"),
        )


class Mentor(Person):
    """Represents an internship mentor (demonstrates sibling inheritance & polymorphism)."""

    def __init__(self, mentor_id: str, full_name: str, email: str, phone: str, domain: str) -> None:
        super().__init__(full_name=full_name, email=email, phone=phone)
        self.mentor_id = mentor_id.strip().upper()
        self.domain = domain.strip()

    def get_role(self) -> str:
        return "Mentor"

    def display_info(self) -> str:
        return (
            f"  Mentor ID : {self.mentor_id}\n"
            f"  Name      : {self.full_name}\n"
            f"  Domain    : {self.domain}\n"
            f"  Email     : {self.email}\n"
            f"  Phone     : {self.phone}"
        )
