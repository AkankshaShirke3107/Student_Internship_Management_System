"""Input validation utilities using regular expressions and safe type casting.

Demonstrates:
- Regular expressions (re.fullmatch)
- String methods (.strip(), .upper(), .title(), .lower())
- Type casting (int, float) with exception handling
- Tuples for fixed validation rules
- Default and keyword arguments
"""

from datetime import datetime
import re

from utils.exceptions import ValidationError

# Compiled regular expression patterns for reuse
STUDENT_ID_PATTERN = re.compile(r"^STU\d{3,}$")
INTERNSHIP_ID_PATTERN = re.compile(r"^INT\d{3,}$")
NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z\s.'-]{1,49}$")
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_PATTERN = re.compile(r"^[6-9]\d{9}$")
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# Fixed tuple of valid attendance statuses
VALID_ATTENDANCE_STATUSES = ("Present", "Absent", "Late")


def validate_student_id(student_id: str) -> str:
    """Validate and normalize a student ID (format: STU001, STU102, etc.)."""
    cleaned = student_id.strip().upper()
    if not STUDENT_ID_PATTERN.fullmatch(cleaned):
        raise ValidationError("Student ID must follow format STU001 (STU followed by at least 3 digits).")
    return cleaned


def validate_internship_id(program_id: str) -> str:
    """Validate and normalize an internship program ID (format: INT001, etc.)."""
    cleaned = program_id.strip().upper()
    if not INTERNSHIP_ID_PATTERN.fullmatch(cleaned):
        raise ValidationError("Internship ID must follow format INT001 (INT followed by at least 3 digits).")
    return cleaned


def validate_name(name: str, field_name: str = "Name") -> str:
    """Validate a person's name (letters, spaces, dot, apostrophe, hyphen)."""
    cleaned = " ".join(name.strip().split()).title()
    if not NAME_PATTERN.fullmatch(cleaned):
        raise ValidationError(f"{field_name} must be 2-50 characters and contain only letters/spaces.")
    return cleaned


def validate_email(email: str) -> str:
    """Validate and normalize an email address."""
    cleaned = email.strip().lower()
    if not EMAIL_PATTERN.fullmatch(cleaned):
        raise ValidationError("Please enter a valid email address (e.g., student@example.com).")
    return cleaned


def validate_phone(phone: str) -> str:
    """Validate a 10-digit Indian mobile number starting with 6-9."""
    cleaned = phone.strip().replace(" ", "").replace("-", "")
    if not PHONE_PATTERN.fullmatch(cleaned):
        raise ValidationError("Phone number must be 10 digits starting with 6, 7, 8, or 9.")
    return cleaned


def validate_date(date_text: str) -> str:
    """Validate a real calendar date string in YYYY-MM-DD format."""
    cleaned = date_text.strip()
    if not DATE_PATTERN.fullmatch(cleaned):
        raise ValidationError("Date must be in YYYY-MM-DD format (e.g., 2026-12-23).")
    try:
        datetime.strptime(cleaned, "%Y-%m-%d")
    except ValueError as error:
        raise ValidationError(f"Invalid calendar date '{cleaned}'.") from error
    return cleaned


def validate_age(age_value: str | int, min_age: int = 16, max_age: int = 60) -> int:
    """Cast and validate student age within a realistic range."""
    try:
        age = int(age_value)
    except (TypeError, ValueError) as error:
        raise ValidationError("Age must be a valid whole number.") from error

    if not (min_age <= age <= max_age):
        raise ValidationError(f"Age must be between {min_age} and {max_age}.")
    return age


def validate_marks(score_value: str | float, max_marks: float = 100.0) -> float:
    """Cast and validate subject marks between 0 and max_marks."""
    try:
        score = float(score_value)
    except (TypeError, ValueError) as error:
        raise ValidationError("Marks must be a valid number.") from error

    if not (0.0 <= score <= max_marks):
        raise ValidationError(f"Marks must be between 0 and {max_marks}.")
    return round(score, 2)


def validate_positive_int(raw_value: str | int, field_name: str = "Value", min_val: int = 1) -> int:
    """Cast and validate a positive integer."""
    try:
        number = int(raw_value)
    except (TypeError, ValueError) as error:
        raise ValidationError(f"{field_name} must be a whole number.") from error

    if number < min_val:
        raise ValidationError(f"{field_name} must be at least {min_val}.")
    return number


def validate_non_empty(text: str, field_name: str = "Field", min_len: int = 2) -> str:
    """Validate that a string field is not blank and meets minimum length."""
    cleaned = " ".join(text.strip().split())
    if len(cleaned) < min_len:
        raise ValidationError(f"{field_name} must be at least {min_len} characters long.")
    return cleaned


def validate_attendance_status(status: str) -> str:
    """Validate attendance status using flexible shortcuts (P/A/L or full word)."""
    cleaned = status.strip().lower()
    mapping = {
        "p": "Present",
        "present": "Present",
        "a": "Absent",
        "absent": "Absent",
        "l": "Late",
        "late": "Late",
    }
    if cleaned not in mapping:
        raise ValidationError(f"Status must be one of {VALID_ATTENDANCE_STATUSES} (or P/A/L).")
    return mapping[cleaned]


def prompt_validated(prompt_text: str, validator, allow_empty: bool = False, default: str | None = None):
    """Repeatedly prompt the user until valid input is provided.

    Uses a while loop and try/except/else to prevent crashing on bad input.
    """
    while True:
        raw = input(prompt_text).strip()
        if raw == "":
            if default is not None:
                return default
            if allow_empty:
                return None
        try:
            validated_value = validator(raw)
        except ValidationError as error:
            print(f"  [Invalid Input] {error}")
            continue
        else:
            return validated_value


def prompt_choice(prompt_text: str, valid_choices: tuple[str, ...]) -> str:
    """Prompt the user for a menu choice belonging to valid_choices."""
    while True:
        choice = input(prompt_text).strip()
        if choice in valid_choices:
            return choice
        print(f"  [Invalid Choice] Please enter one of: {', '.join(valid_choices)}")
