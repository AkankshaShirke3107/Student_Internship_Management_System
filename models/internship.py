"""Object-Oriented models for internship programs and student enrollments.

Demonstrates:
- Classes, objects, constructors (__init__)
- Class variables vs instance variables
- Encapsulation with @property
- Inheritance and method overriding (StipendInternship inherits InternshipProgram)
- Date calculations using datetime.strptime
"""

from datetime import datetime
from typing import Any

from utils.validation import validate_date, validate_internship_id, validate_non_empty, validate_positive_int

# Fixed tuple of allowed internship enrollment statuses
VALID_INTERNSHIP_STATUSES = ("Enrolled", "In Progress", "Completed", "Withdrawn")


class InternshipProgram:
    """Represents an internship program offered by the institute."""

    max_default_capacity = 30
    total_programs_created = 0

    def __init__(
        self,
        program_id: str,
        title: str,
        domain: str,
        mentor_name: str,
        start_date: str,
        end_date: str,
        capacity: int = 30,
        skills: list[str] | None = None,
        enrollments: dict[str, dict[str, str]] | None = None,
    ) -> None:
        self.program_id = validate_internship_id(program_id)
        self.title = validate_non_empty(title, "Program Title", 3)
        self.domain = validate_non_empty(domain, "Domain", 2)
        self.mentor_name = validate_non_empty(mentor_name, "Mentor Name", 2)
        self.start_date = validate_date(start_date)
        self.end_date = validate_date(end_date)
        self._capacity = validate_positive_int(capacity, "Capacity", 1)
        # Store unique normalized skills as a sorted list
        self.skills = sorted({s.strip().title() for s in (skills or []) if s.strip()})
        # Maps student_id -> {"enrolled_on": str, "status": str}
        self.enrollments: dict[str, dict[str, str]] = enrollments if enrollments is not None else {}
        InternshipProgram.total_programs_created += 1

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def active_count(self) -> int:
        """Count students currently holding active seats (excluding withdrawn)."""
        return sum(1 for info in self.enrollments.values() if info.get("status") != "Withdrawn")

    @property
    def seats_available(self) -> int:
        return max(0, self._capacity - self.active_count)

    def duration_days(self) -> int:
        """Calculate program duration in days using datetime."""
        start = datetime.strptime(self.start_date, "%Y-%m-%d")
        end = datetime.strptime(self.end_date, "%Y-%m-%d")
        return max(0, (end - start).days)

    def get_program_type(self) -> str:
        """Return the internship type label (overridden in StipendInternship)."""
        return "Unpaid / Academic"

    def display_info(self) -> str:
        """Return formatted details of the internship program."""
        skills_text = ", ".join(self.skills) if self.skills else "General"
        return (
            f"  Program ID  : {self.program_id}\n"
            f"  Title       : {self.title}\n"
            f"  Type        : {self.get_program_type()}\n"
            f"  Domain      : {self.domain}\n"
            f"  Mentor      : {self.mentor_name}\n"
            f"  Duration    : {self.start_date} to {self.end_date} ({self.duration_days()} days)\n"
            f"  Seats       : {self.active_count}/{self.capacity} filled ({self.seats_available} left)\n"
            f"  Skills      : {skills_text}"
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize program details to a JSON-compatible dictionary."""
        return {
            "program_id": self.program_id,
            "program_type": "standard",
            "title": self.title,
            "domain": self.domain,
            "mentor_name": self.mentor_name,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "capacity": self._capacity,
            "skills": self.skills,
            "enrollments": self.enrollments,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "InternshipProgram":
        """Recreate the appropriate InternshipProgram subclass from a dictionary."""
        if data.get("program_type") == "stipend":
            return StipendInternship(
                program_id=data["program_id"],
                title=data["title"],
                domain=data["domain"],
                mentor_name=data["mentor_name"],
                start_date=data["start_date"],
                end_date=data["end_date"],
                stipend_amount=data.get("stipend_amount", 0.0),
                capacity=data.get("capacity", cls.max_default_capacity),
                skills=data.get("skills", []),
                enrollments=data.get("enrollments", {}),
            )
        return cls(
            program_id=data["program_id"],
            title=data["title"],
            domain=data["domain"],
            mentor_name=data["mentor_name"],
            start_date=data["start_date"],
            end_date=data["end_date"],
            capacity=data.get("capacity", cls.max_default_capacity),
            skills=data.get("skills", []),
            enrollments=data.get("enrollments", {}),
        )


class StipendInternship(InternshipProgram):
    """Subclass representing a paid/stipend internship program."""

    def __init__(
        self,
        program_id: str,
        title: str,
        domain: str,
        mentor_name: str,
        start_date: str,
        end_date: str,
        stipend_amount: float,
        capacity: int = 30,
        skills: list[str] | None = None,
        enrollments: dict[str, dict[str, str]] | None = None,
    ) -> None:
        super().__init__(
            program_id=program_id,
            title=title,
            domain=domain,
            mentor_name=mentor_name,
            start_date=start_date,
            end_date=end_date,
            capacity=capacity,
            skills=skills,
            enrollments=enrollments,
        )
        self.stipend_amount = max(0.0, float(stipend_amount))

    def get_program_type(self) -> str:
        """Override parent method to display monthly stipend info."""
        return f"Paid (INR {self.stipend_amount:,.0f}/month)"

    def display_info(self) -> str:
        """Extend parent display_info() via super()."""
        return super().display_info()

    def to_dict(self) -> dict[str, Any]:
        """Include stipend metadata in the serialized dictionary."""
        data = super().to_dict()
        data["program_type"] = "stipend"
        data["stipend_amount"] = self.stipend_amount
        return data
