"""Service layer for managing internship programs and student enrollments.

Demonstrates:
- Set operations: union (|), intersection (&), difference (-)
- Nested if statements for eligibility and seat checks
- List, set, and dictionary comprehensions
- Date/time stamping with datetime
- Polymorphic handling of InternshipProgram and StipendInternship
"""

from datetime import datetime

from models.internship import InternshipProgram, StipendInternship, VALID_INTERNSHIP_STATUSES
from utils.exceptions import DuplicateIDError, RecordNotFoundError, ValidationError
from utils.file_handler import append_log, load_json, save_json
from utils.validation import validate_internship_id, validate_student_id

INTERNSHIPS_FILE = "internships.json"


class InternshipService:
    """Manages internship programs and student registrations for them."""

    def __init__(self) -> None:
        self.programs: dict[str, InternshipProgram] = {}
        self.load()

    def load(self) -> None:
        """Load internship program records from data/internships.json."""
        self.programs.clear()
        raw_programs = load_json(INTERNSHIPS_FILE, default=[], expected_type=list)
        for item in raw_programs:
            try:
                program = InternshipProgram.from_dict(item)
            except (KeyError, TypeError, ValueError, ValidationError) as error:
                append_log(f"Skipped invalid internship entry during load: {error}", "WARN")
                continue
            self.programs[program.program_id] = program

    def save(self) -> bool:
        """Persist all internship programs to data/internships.json."""
        ordered = [p.to_dict() for p in sorted(self.programs.values(), key=lambda prog: prog.program_id)]
        return save_json(INTERNSHIPS_FILE, ordered)

    def generate_next_id(self) -> str:
        """Generate the next suggested internship ID."""
        if not self.programs:
            return "INT001"
        numbers = [int(pid[3:]) for pid in self.programs.keys() if pid[3:].isdigit()]
        return f"INT{max(numbers, default=0) + 1:03d}"

    def add_program(
        self,
        program_id: str,
        title: str,
        domain: str,
        mentor_name: str,
        start_date: str,
        end_date: str,
        capacity: int = 30,
        skills: list[str] | None = None,
        stipend_amount: float = 0.0,
    ) -> InternshipProgram:
        """Create a new internship program (standard or stipend-based)."""
        normalized_id = validate_internship_id(program_id)
        if normalized_id in self.programs:
            raise DuplicateIDError(f"Internship ID '{normalized_id}' already exists.")

        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        if end_dt <= start_dt:
            raise ValidationError("End date must be after the start date.")

        if stipend_amount > 0:
            program: InternshipProgram = StipendInternship(
                program_id=normalized_id,
                title=title,
                domain=domain,
                mentor_name=mentor_name,
                start_date=start_date,
                end_date=end_date,
                stipend_amount=stipend_amount,
                capacity=capacity,
                skills=skills,
            )
        else:
            program = InternshipProgram(
                program_id=normalized_id,
                title=title,
                domain=domain,
                mentor_name=mentor_name,
                start_date=start_date,
                end_date=end_date,
                capacity=capacity,
                skills=skills,
            )

        self.programs[normalized_id] = program
        self.save()
        append_log(f"Added internship {program.program_id} - {program.title}")
        return program

    def get_program(self, program_id: str) -> InternshipProgram:
        """Retrieve a program by ID or raise RecordNotFoundError."""
        normalized_id = validate_internship_id(program_id)
        program = self.programs.get(normalized_id)
        if program is None:
            raise RecordNotFoundError(f"No internship program found with ID '{normalized_id}'.")
        return program

    def get_all_programs(self) -> list[InternshipProgram]:
        """Return all programs sorted by program_id."""
        return sorted(self.programs.values(), key=lambda p: p.program_id)

    def enroll_student(self, program_id: str, student_id: str) -> None:
        """Register a student in an internship program with nested eligibility checks."""
        program = self.get_program(program_id)
        sid = validate_student_id(student_id)

        # Nested if checks: first duplicate enrollment, then seat availability
        if sid in program.enrollments:
            current_status = program.enrollments[sid].get("status", "Enrolled")
            if current_status != "Withdrawn":
                raise DuplicateIDError(
                    f"Student '{sid}' is already registered in {program.program_id} (Status: {current_status})."
                )
        else:
            if program.seats_available <= 0:
                raise ValidationError(f"Internship '{program.program_id}' is full (0 seats remaining).")

        program.enrollments[sid] = {
            "enrolled_on": datetime.now().strftime("%Y-%m-%d"),
            "status": "Enrolled",
        }
        self.save()
        append_log(f"Enrolled student {sid} in internship {program.program_id}")

    def update_enrollment_status(self, program_id: str, student_id: str, new_status: str) -> None:
        """Update a student's status inside a specific internship program."""
        program = self.get_program(program_id)
        sid = validate_student_id(student_id)
        if sid not in program.enrollments:
            raise RecordNotFoundError(f"Student '{sid}' is not enrolled in '{program.program_id}'.")
        if new_status not in VALID_INTERNSHIP_STATUSES:
            raise ValidationError(f"Status must be one of {VALID_INTERNSHIP_STATUSES}.")

        program.enrollments[sid]["status"] = new_status
        self.save()
        append_log(f"Updated internship status for {sid} in {program.program_id} to '{new_status}'")

    def remove_student_records(self, student_id: str) -> int:
        """Remove a deleted student from all internship enrollment dictionaries."""
        sid = validate_student_id(student_id)
        removed_count = 0
        for program in self.programs.values():
            if program.enrollments.pop(sid, None) is not None:
                removed_count += 1
        if removed_count > 0:
            self.save()
            append_log(f"Removed {sid} from {removed_count} internship enrollment(s)", "WARN")
        return removed_count

    def get_student_internships(self, student_id: str) -> list[tuple[InternshipProgram, dict[str, str]]]:
        """Return all (program, enrollment_info) pairs for a given student."""
        sid = validate_student_id(student_id)
        return [
            (program, program.enrollments[sid])
            for program in self.get_all_programs()
            if sid in program.enrollments
        ]

    def get_enrollment_analytics(self, all_registered_student_ids: set[str]) -> dict[str, set[str] | int]:
        """Analyze internship participation using Python set operations (|, &, -)."""
        enrolled_sets = [
            {sid for sid, info in prog.enrollments.items() if info.get("status") != "Withdrawn"}
            for prog in self.programs.values()
        ]
        # Set union (|): all students enrolled in at least one internship
        any_enrolled: set[str] = set()
        for id_set in enrolled_sets:
            any_enrolled = any_enrolled | id_set

        # Set difference (-): registered students not yet in any internship
        not_enrolled = all_registered_student_ids - any_enrolled

        # Set intersection (&): students enrolled in multiple programs simultaneously
        multi_enrolled: set[str] = set()
        program_list = list(enrolled_sets)
        for i in range(len(program_list)):
            for j in range(i + 1, len(program_list)):
                multi_enrolled = multi_enrolled | (program_list[i] & program_list[j])

        return {
            "any_enrolled": any_enrolled,
            "not_enrolled": not_enrolled,
            "multi_enrolled": multi_enrolled,
            "total_active_enrollments": sum(len(s) for s in enrolled_sets),
        }

    def compare_program_skills(self, program_id_a: str, program_id_b: str) -> dict[str, set[str]]:
        """Compare skills of two programs using set intersection, union, and difference."""
        skills_a = set(self.get_program(program_id_a).skills)
        skills_b = set(self.get_program(program_id_b).skills)
        return {
            "common": skills_a & skills_b,
            "combined": skills_a | skills_b,
            "only_first": skills_a - skills_b,
            "only_second": skills_b - skills_a,
        }
