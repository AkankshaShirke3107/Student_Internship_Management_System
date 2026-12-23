"""Service layer for recording and analyzing student attendance.

Demonstrates:
- Dictionary and list structures persisted to JSON
- Generator function for low-attendance alerts
- Date validation and formatting with datetime
- Exception handling for division by zero
- Dictionary and list comprehensions
"""

from datetime import date
from typing import Iterator

from utils.exceptions import RecordNotFoundError
from utils.file_handler import append_log, load_json, save_json
from utils.validation import validate_attendance_status, validate_date, validate_student_id

ATTENDANCE_FILE = "attendance.json"


class AttendanceService:
    """Stores attendance as {student_id: {YYYY-MM-DD: 'Present'|'Absent'|'Late'}}."""

    def __init__(self) -> None:
        self.records: dict[str, dict[str, str]] = {}
        self.load()

    def load(self) -> None:
        """Load attendance dictionary from data/attendance.json."""
        loaded = load_json(ATTENDANCE_FILE, default={}, expected_type=dict)
        self.records = {
            str(sid).upper(): dict(dates)
            for sid, dates in loaded.items()
            if isinstance(dates, dict)
        }

    def save(self) -> bool:
        """Persist attendance records to data/attendance.json."""
        sorted_records = {
            sid: dict(sorted(dates.items()))
            for sid, dates in sorted(self.records.items())
        }
        return save_json(ATTENDANCE_FILE, sorted_records)

    def mark_attendance(self, student_id: str, status: str, attendance_date: str | None = None) -> tuple[str, str, str]:
        """Record or update attendance for a single student on a given date."""
        sid = validate_student_id(student_id)
        normalized_status = validate_attendance_status(status)
        day_str = validate_date(attendance_date) if attendance_date else date.today().strftime("%Y-%m-%d")

        # setdefault initializes an empty dict if the student has no entries yet
        student_log = self.records.setdefault(sid, {})
        student_log[day_str] = normalized_status
        self.save()
        append_log(f"Attendance marked: {sid} on {day_str} -> {normalized_status}")
        return sid, day_str, normalized_status

    def get_student_attendance(self, student_id: str) -> dict[str, str]:
        """Return date->status mapping for a student sorted chronologically."""
        sid = validate_student_id(student_id)
        return dict(sorted(self.records.get(sid, {}).items()))

    def calculate_summary(self, student_id: str) -> dict[str, int | float]:
        """Calculate present, absent, late counts and attendance percentage."""
        log = self.get_student_attendance(student_id)
        present = sum(1 for status in log.values() if status == "Present")
        late = sum(1 for status in log.values() if status == "Late")
        absent = sum(1 for status in log.values() if status == "Absent")
        total_days = len(log)

        # Late counts as attended (0.75 weight? Keep simple and transparent: Present + Late = attended)
        try:
            percentage = ((present + late) / total_days) * 100.0
        except ZeroDivisionError:
            percentage = 0.0

        return {
            "total_days": total_days,
            "present": present,
            "late": late,
            "absent": absent,
            "percentage": round(percentage, 2),
        }

    def get_attendance_by_date(self, attendance_date: str) -> dict[str, str]:
        """Return {student_id: status} for a specific date using a dict comprehension."""
        day_str = validate_date(attendance_date)
        return {
            sid: dates[day_str]
            for sid, dates in sorted(self.records.items())
            if day_str in dates
        }

    def iter_low_attendance(self, threshold: float = 75.0) -> Iterator[tuple[str, float, int]]:
        """Generator yielding (student_id, percentage, total_days) below the threshold."""
        for sid in sorted(self.records.keys()):
            summary = self.calculate_summary(sid)
            if summary["total_days"] > 0 and summary["percentage"] < threshold:
                yield sid, float(summary["percentage"]), int(summary["total_days"])

    def remove_student_records(self, student_id: str) -> bool:
        """Delete attendance history when a student record is removed."""
        sid = validate_student_id(student_id)
        existed = self.records.pop(sid, None) is not None
        if existed:
            self.save()
            append_log(f"Removed attendance records for {sid}", "WARN")
        return existed

    def get_dates_recorded(self) -> list[str]:
        """Return sorted unique attendance dates using a set comprehension."""
        unique_dates = {day for dates in self.records.values() for day in dates.keys()}
        return sorted(unique_dates)
