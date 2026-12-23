"""Student & Internship Management System Using Python.

DevTech IT Solution - Full Stack Development Department
Document ID: DTS/FSD/PY/2026/001 | Technology: Python (Standard Library Only)

Run with:
    python main.py
"""

from datetime import date

from models import VALID_COURSES, VALID_INTERNSHIP_STATUSES
from services import (
    AttendanceService,
    CORE_SUBJECTS,
    InternshipService,
    KaggleDatasetService,
    PerformanceService,
    StudentService,
)
from utils import (
    DuplicateIDError,
    RecordNotFoundError,
    ValidationError,
    append_log,
    read_log,
)
from utils.file_handler import get_storage_status
from utils.validation import (
    prompt_choice,
    prompt_validated,
    validate_age,
    validate_attendance_status,
    validate_date,
    validate_email,
    validate_internship_id,
    validate_marks,
    validate_name,
    validate_non_empty,
    validate_phone,
    validate_positive_int,
    validate_student_id,
)

LINE = "=" * 68
SUB_LINE = "-" * 68
DATA_FILES = ("students.json", "internships.json", "attendance.json", "performance.json", "dataset_summary.json")


class ManagementApp:
    """Menu-driven console controller coordinating all service layers."""

    def __init__(self) -> None:
        self.student_service = StudentService()
        self.internship_service = InternshipService()
        self.attendance_service = AttendanceService()
        self.performance_service = PerformanceService()
        self.dataset_service = KaggleDatasetService()
        append_log("Application started.")

    # ------------------------------------------------------------------
    # Display helpers
    # ------------------------------------------------------------------
    @staticmethod
    def print_header(title: str) -> None:
        print(f"\n{LINE}")
        print(f"  {title}")
        print(LINE)

    @staticmethod
    def print_table(headers: tuple[str, ...], rows: list[list[str]], title: str = "") -> None:
        """Render a clean text table with automatic column widths."""
        if title:
            print(f"\n  {title}")
            print(f"  {SUB_LINE[:-2]}")
        if not rows:
            print("  (No records to display.)")
            return

        widths = [len(header) for header in headers]
        for row in rows:
            for idx, cell in enumerate(row):
                widths[idx] = max(widths[idx], len(str(cell)))

        header_line = " | ".join(str(h).ljust(widths[i]) for i, h in enumerate(headers))
        sep_line = "-+-".join("-" * w for w in widths)
        print(f"  {header_line}")
        print(f"  {sep_line}")
        for row in rows:
            print("  " + " | ".join(str(cell).ljust(widths[i]) for i, cell in enumerate(row)))

    def select_course(self, current_course: str | None = None) -> str:
        """Display course options and return the selected course string."""
        print("\n  Available Courses:")
        for index, course in enumerate(VALID_COURSES, start=1):
            print(f"    {index}. {course}")
        print(f"    {len(VALID_COURSES) + 1}. Custom Course")
        if current_course:
            print(f"    (Press Enter to keep: {current_course})")

        while True:
            raw = input("  Select course number: ").strip()
            if raw == "" and current_course is not None:
                return current_course
            if raw.isdigit():
                choice_num = int(raw)
                if 1 <= choice_num <= len(VALID_COURSES):
                    return VALID_COURSES[choice_num - 1]
                if choice_num == len(VALID_COURSES) + 1:
                    return prompt_validated("  Enter custom course name: ", lambda v: validate_non_empty(v, "Course", 2))
            print("  [Invalid Choice] Enter a valid course number from the list.")

    # ------------------------------------------------------------------
    # 1. Student Registration
    # ------------------------------------------------------------------
    def handle_register_student(self) -> None:
        self.print_header("1. STUDENT REGISTRATION")
        suggested_id = self.student_service.generate_next_id()
        print(f"  (Suggested unique ID: {suggested_id})")

        while True:
            student_id = prompt_validated(
                f"  Student ID [{suggested_id}]: ",
                validate_student_id,
                default=suggested_id,
            )
            if student_id in self.student_service.students:
                print(f"  [Duplicate ID] '{student_id}' is already registered. Choose another ID.")
                continue
            break

        full_name = prompt_validated("  Full Name: ", lambda v: validate_name(v, "Full Name"))
        age = prompt_validated("  Age (16-60): ", validate_age)
        email = prompt_validated("  Email: ", validate_email)
        phone = prompt_validated("  Phone (10 digits): ", validate_phone)
        course = self.select_course()
        year = prompt_validated("  Academic Year (1-4): ", lambda v: validate_age(v, 1, 4))

        try:
            student = self.student_service.register_student(
                student_id=student_id,
                full_name=full_name,
                age=age,
                email=email,
                phone=phone,
                course=course,
                year=year,
            )
        except (DuplicateIDError, ValidationError) as error:
            print(f"\n  [Error] {error}")
        else:
            print("\n  [Success] Student registered and saved successfully!")
            print(student.display_info())

    # ------------------------------------------------------------------
    # 2. View Student Details
    # ------------------------------------------------------------------
    def handle_view_students(self) -> None:
        self.print_header("2. VIEW STUDENT DETAILS")
        print("  1. View All Students")
        print("  2. Filter Students by Course (Generator)")
        print("  3. Search Students by Name")
        print("  0. Back to Main Menu")
        choice = prompt_choice("  Enter option: ", ("1", "2", "3", "0"))

        match choice:
            case "1":
                students = self.student_service.get_all_students()
                title = f"Registered Students (Total: {len(students)})"
            case "2":
                course_term = input("  Enter course keyword (e.g., Full Stack, Python): ").strip()
                students = list(self.student_service.iter_by_course(course_term))
                title = f"Students matching course '{course_term}'"
            case "3":
                name_term = input("  Enter student name keyword: ").strip()
                students = self.student_service.search_by_name(name_term)
                title = f"Students matching name '{name_term}'"
            case "0":
                return

        rows = [
            [s.student_id, s.full_name, str(s.age), s.course, f"Y{s.year}", s.phone, s.email]
            for s in students
        ]
        self.print_table(
            ("ID", "Name", "Age", "Course", "Year", "Phone", "Email"),
            rows,
            title=title,
        )

    # ------------------------------------------------------------------
    # 3. Update Student Information
    # ------------------------------------------------------------------
    def handle_update_student(self) -> None:
        self.print_header("3. UPDATE STUDENT INFORMATION")
        student_id = prompt_validated("  Enter Student ID to update: ", validate_student_id)
        try:
            student = self.student_service.get_student(student_id)
        except RecordNotFoundError as error:
            print(f"  [Not Found] {error}")
            return

        print("\n  Current Details:")
        print(student.display_info())
        print("\n  Press Enter to keep the existing value.")

        new_name = prompt_validated(
            f"  Full Name [{student.full_name}]: ",
            lambda v: validate_name(v, "Full Name"),
            allow_empty=True,
        )
        new_age = prompt_validated(
            f"  Age [{student.age}]: ",
            validate_age,
            allow_empty=True,
        )
        new_email = prompt_validated(
            f"  Email [{student.email}]: ",
            validate_email,
            allow_empty=True,
        )
        new_phone = prompt_validated(
            f"  Phone [{student.phone}]: ",
            validate_phone,
            allow_empty=True,
        )
        change_course = input("  Change course? (y/N): ").strip().lower()
        new_course = self.select_course(student.course) if change_course == "y" else None
        new_year = prompt_validated(
            f"  Year [{student.year}]: ",
            lambda v: validate_age(v, 1, 4),
            allow_empty=True,
        )

        try:
            updated = self.student_service.update_student(
                student_id,
                full_name=new_name,
                age=new_age,
                email=new_email,
                phone=new_phone,
                course=new_course,
                year=new_year,
            )
        except (RecordNotFoundError, ValidationError) as error:
            print(f"  [Error] {error}")
        else:
            print("\n  [Success] Student information updated!")
            print(updated.display_info())

    # ------------------------------------------------------------------
    # 4. Delete Student Record
    # ------------------------------------------------------------------
    def handle_delete_student(self) -> None:
        self.print_header("4. DELETE STUDENT RECORD")
        student_id = prompt_validated("  Enter Student ID to delete: ", validate_student_id)
        try:
            student = self.student_service.get_student(student_id)
        except RecordNotFoundError as error:
            print(f"  [Not Found] {error}")
            return

        print("\n  Record Selected for Deletion:")
        print(student.display_info())
        confirm = input("\n  This also removes linked internship, attendance & marks records. Confirm (yes/no): ").strip().lower()
        if confirm not in ("yes", "y"):
            print("  Deletion cancelled.")
            return

        try:
            removed = self.student_service.delete_student(student_id)
            internships_removed = self.internship_service.remove_student_records(student_id)
            att_removed = self.attendance_service.remove_student_records(student_id)
            perf_removed = self.performance_service.remove_student_records(student_id)
        except RecordNotFoundError as error:
            print(f"  [Error] {error}")
        else:
            print(f"\n  [Success] Deleted student {removed.student_id} ({removed.full_name}).")
            print(
                f"  Linked records cleaned -> Internships: {internships_removed}, "
                f"Attendance: {'Yes' if att_removed else 'No'}, Marks: {'Yes' if perf_removed else 'No'}"
            )

    # ------------------------------------------------------------------
    # 5. Internship Program Registration & Management
    # ------------------------------------------------------------------
    def handle_internships(self) -> None:
        while True:
            self.print_header("5. INTERNSHIP PROGRAM MANAGEMENT")
            print("  1. View All Internship Programs")
            print("  2. Register Student for an Internship")
            print("  3. Add New Internship Program")
            print("  4. Update Student Internship Status")
            print("  5. View Program Enrollments")
            print("  6. Enrollment & Skill Analytics (Set Operations)")
            print("  0. Back to Main Menu")
            choice = prompt_choice("  Enter option: ", ("1", "2", "3", "4", "5", "6", "0"))

            match choice:
                case "1":
                    self._view_internship_programs()
                case "2":
                    self._enroll_student_internship()
                case "3":
                    self._add_internship_program()
                case "4":
                    self._update_internship_status()
                case "5":
                    self._view_program_enrollments()
                case "6":
                    self._show_internship_analytics()
                case "0":
                    return

    def _view_internship_programs(self) -> None:
        programs = self.internship_service.get_all_programs()
        if not programs:
            print("\n  No internship programs available.")
            return
        print(f"\n  Available Internship Programs ({len(programs)}):")
        for program in programs:
            print(f"\n  {SUB_LINE[:-2]}")
            print(program.display_info())

    def _enroll_student_internship(self) -> None:
        self._view_internship_programs()
        if not self.internship_service.programs:
            return
        student_id = prompt_validated("\n  Enter Student ID: ", validate_student_id)
        if student_id not in self.student_service.students:
            print(f"  [Not Found] Register student '{student_id}' first.")
            return
        program_id = prompt_validated("  Enter Internship Program ID: ", validate_internship_id)

        try:
            self.internship_service.enroll_student(program_id, student_id)
        except (DuplicateIDError, RecordNotFoundError, ValidationError) as error:
            print(f"  [Error] {error}")
        else:
            student = self.student_service.students[student_id]
            program = self.internship_service.programs[program_id]
            print(f"\n  [Success] Enrolled {student.full_name} ({student_id}) in '{program.title}'.")

    def _add_internship_program(self) -> None:
        suggested = self.internship_service.generate_next_id()
        program_id = prompt_validated(
            f"  Program ID [{suggested}]: ",
            validate_internship_id,
            default=suggested,
        )
        title = prompt_validated("  Program Title: ", lambda v: validate_non_empty(v, "Title", 3))
        domain = prompt_validated("  Domain: ", lambda v: validate_non_empty(v, "Domain", 2))
        mentor = prompt_validated("  Mentor Name: ", lambda v: validate_name(v, "Mentor Name"))
        start_date = prompt_validated("  Start Date (YYYY-MM-DD): ", validate_date)
        end_date = prompt_validated("  End Date (YYYY-MM-DD): ", validate_date)
        capacity = prompt_validated("  Capacity (default 30): ", lambda v: validate_positive_int(v, "Capacity", 1), default=30)
        skills_raw = input("  Skills (comma-separated, e.g., Python, Git, SQL): ").strip()
        skills = [s.strip() for s in skills_raw.split(",") if s.strip()]
        stipend_raw = input("  Monthly Stipend in INR (0 for unpaid): ").strip()
        try:
            stipend = float(stipend_raw) if stipend_raw else 0.0
            if stipend < 0:
                raise ValueError("Stipend cannot be negative.")
        except ValueError:
            print("  [Invalid Input] Stipend must be a non-negative number. Defaulting to 0.")
            stipend = 0.0

        try:
            program = self.internship_service.add_program(
                program_id=program_id,
                title=title,
                domain=domain,
                mentor_name=mentor,
                start_date=start_date,
                end_date=end_date,
                capacity=capacity,
                skills=skills,
                stipend_amount=stipend,
            )
        except (DuplicateIDError, ValidationError) as error:
            print(f"  [Error] {error}")
        else:
            print("\n  [Success] Internship program added!")
            print(program.display_info())

    def _update_internship_status(self) -> None:
        program_id = prompt_validated("  Enter Internship Program ID: ", validate_internship_id)
        student_id = prompt_validated("  Enter Student ID: ", validate_student_id)
        print("  Select New Status:")
        for idx, status in enumerate(VALID_INTERNSHIP_STATUSES, start=1):
            print(f"    {idx}. {status}")
        choice = prompt_choice("  Choice: ", tuple(str(i) for i in range(1, len(VALID_INTERNSHIP_STATUSES) + 1)))
        new_status = VALID_INTERNSHIP_STATUSES[int(choice) - 1]
        try:
            self.internship_service.update_enrollment_status(program_id, student_id, new_status)
        except (RecordNotFoundError, ValidationError) as error:
            print(f"  [Error] {error}")
        else:
            print(f"\n  [Success] Status for {student_id} in {program_id} updated to '{new_status}'.")

    def _view_program_enrollments(self) -> None:
        program_id = prompt_validated("  Enter Internship Program ID: ", validate_internship_id)
        try:
            program = self.internship_service.get_program(program_id)
        except RecordNotFoundError as error:
            print(f"  [Not Found] {error}")
            return

        rows: list[list[str]] = []
        for sid, info in sorted(program.enrollments.items()):
            stu_name = self.student_service.students[sid].full_name if sid in self.student_service.students else "(Unknown)"
            rows.append([sid, stu_name, info.get("enrolled_on", "-"), info.get("status", "-")])
        self.print_table(
            ("Student ID", "Name", "Enrolled On", "Status"),
            rows,
            title=f"Enrollments for {program.program_id} - {program.title}",
        )

    def _show_internship_analytics(self) -> None:
        all_ids = self.student_service.get_student_ids()
        analytics = self.internship_service.get_enrollment_analytics(all_ids)
        print("\n  Internship Participation Summary (Set Operations):")
        print(f"    Total Registered Students       : {len(all_ids)}")
        print(f"    Active Enrollments (all progs)  : {analytics['total_active_enrollments']}")
        print(f"    Enrolled in >=1 Program (Union) : {sorted(analytics['any_enrolled'])}")
        print(f"    Not Yet Enrolled (Difference)   : {sorted(analytics['not_enrolled'])}")
        print(f"    In Multiple Programs (Intersect): {sorted(analytics['multi_enrolled'])}")

        if len(self.internship_service.programs) >= 2:
            ids = sorted(self.internship_service.programs.keys())
            comparison = self.internship_service.compare_program_skills(ids[0], ids[1])
            print(f"\n  Skill Comparison ({ids[0]} vs {ids[1]}):")
            print(f"    Common Skills (Intersection) : {sorted(comparison['common']) or 'None'}")
            print(f"    Only in {ids[0]} (Difference)  : {sorted(comparison['only_first']) or 'None'}")
            print(f"    Only in {ids[1]} (Difference)  : {sorted(comparison['only_second']) or 'None'}")

    # ------------------------------------------------------------------
    # 6. Attendance Management
    # ------------------------------------------------------------------
    def handle_attendance(self) -> None:
        while True:
            self.print_header("6. ATTENDANCE MANAGEMENT")
            print("  1. Mark Attendance (Single Student)")
            print("  2. Mark Bulk Attendance (All Students for a Date)")
            print("  3. View Student Attendance History & Percentage")
            print("  4. View Attendance by Date")
            print("  5. Low Attendance Alert (< 75%)")
            print("  0. Back to Main Menu")
            choice = prompt_choice("  Enter option: ", ("1", "2", "3", "4", "5", "0"))

            match choice:
                case "1":
                    self._mark_single_attendance()
                case "2":
                    self._mark_bulk_attendance()
                case "3":
                    self._view_student_attendance()
                case "4":
                    self._view_date_attendance()
                case "5":
                    self._show_low_attendance()
                case "0":
                    return

    def _mark_single_attendance(self) -> None:
        student_id = prompt_validated("  Enter Student ID: ", validate_student_id)
        if student_id not in self.student_service.students:
            print(f"  [Not Found] No student found with ID '{student_id}'.")
            return
        today_str = date.today().strftime("%Y-%m-%d")
        att_date = prompt_validated(f"  Date YYYY-MM-DD [{today_str}]: ", validate_date, default=today_str)
        status = prompt_validated("  Status (P=Present, A=Absent, L=Late): ", validate_attendance_status)
        sid, day_str, norm_status = self.attendance_service.mark_attendance(student_id, status, att_date)
        print(f"\n  [Success] Marked {sid} as '{norm_status}' on {day_str}.")

    def _mark_bulk_attendance(self) -> None:
        students = self.student_service.get_all_students()
        if not students:
            print("  No students registered yet.")
            return
        today_str = date.today().strftime("%Y-%m-%d")
        att_date = prompt_validated(f"  Date YYYY-MM-DD [{today_str}]: ", validate_date, default=today_str)
        print("  Enter P (Present), A (Absent), L (Late), or S (Skip):")
        recorded = 0
        for student in students:
            while True:
                raw = input(f"    {student.student_id} - {student.full_name}: ").strip()
                if raw.lower() == "s":
                    break
                try:
                    status = validate_attendance_status(raw)
                except ValidationError as error:
                    print(f"      [Invalid] {error}")
                    continue
                self.attendance_service.mark_attendance(student.student_id, status, att_date)
                recorded += 1
                break
        print(f"\n  [Success] Saved attendance for {recorded} student(s) on {att_date}.")

    def _view_student_attendance(self) -> None:
        student_id = prompt_validated("  Enter Student ID: ", validate_student_id)
        if student_id not in self.student_service.students:
            print(f"  [Not Found] No student found with ID '{student_id}'.")
            return
        student = self.student_service.students[student_id]
        log = self.attendance_service.get_student_attendance(student_id)
        summary = self.attendance_service.calculate_summary(student_id)

        rows = [[day, status] for day, status in log.items()]
        self.print_table(("Date", "Status"), rows, title=f"Attendance Log - {student.full_name} ({student_id})")
        print(
            f"\n  Summary -> Total: {summary['total_days']} | Present: {summary['present']} | "
            f"Late: {summary['late']} | Absent: {summary['absent']} | Attendance: {summary['percentage']:.2f}%"
        )

    def _view_date_attendance(self) -> None:
        dates = self.attendance_service.get_dates_recorded()
        if dates:
            print(f"  Recorded dates: {', '.join(dates[-7:])}")
        today_str = date.today().strftime("%Y-%m-%d")
        att_date = prompt_validated(f"  Enter Date YYYY-MM-DD [{today_str}]: ", validate_date, default=today_str)
        day_records = self.attendance_service.get_attendance_by_date(att_date)
        rows = [
            [sid, self.student_service.students[sid].full_name if sid in self.student_service.students else "-", status]
            for sid, status in day_records.items()
        ]
        self.print_table(("Student ID", "Name", "Status"), rows, title=f"Attendance on {att_date}")

    def _show_low_attendance(self) -> None:
        low_records = list(self.attendance_service.iter_low_attendance(threshold=75.0))
        rows = [
            [
                sid,
                self.student_service.students[sid].full_name if sid in self.student_service.students else "-",
                f"{pct:.2f}%",
                str(days),
            ]
            for sid, pct, days in low_records
        ]
        self.print_table(("Student ID", "Name", "Attendance %", "Days Recorded"), rows, title="Low Attendance Alert (< 75%)")

    # ------------------------------------------------------------------
    # 7. Marks & Performance Management
    # ------------------------------------------------------------------
    def handle_performance(self) -> None:
        while True:
            self.print_header("7. MARKS & PERFORMANCE MANAGEMENT")
            print("  1. Enter / Update All Core Subject Marks")
            print("  2. Enter / Update Single Subject Mark")
            print("  3. View Student Report Card")
            print("  4. View Performance Leaderboard (Lambda Sort)")
            print("  5. Subject-wise Average Analytics")
            print("  0. Back to Main Menu")
            choice = prompt_choice("  Enter option: ", ("1", "2", "3", "4", "5", "0"))

            match choice:
                case "1":
                    self._enter_all_marks()
                case "2":
                    self._enter_single_mark()
                case "3":
                    self._view_report_card()
                case "4":
                    self._view_leaderboard()
                case "5":
                    self._view_subject_analytics()
                case "0":
                    return

    def _enter_all_marks(self) -> None:
        student_id = prompt_validated("  Enter Student ID: ", validate_student_id)
        if student_id not in self.student_service.students:
            print(f"  [Not Found] No student found with ID '{student_id}'.")
            return
        print("  Enter marks out of 100 for each core subject:")
        subject_scores: dict[str, float] = {}
        for subject in CORE_SUBJECTS:
            score = prompt_validated(f"    {subject}: ", validate_marks)
            subject_scores[subject] = score
        self.performance_service.set_bulk_marks(student_id, subject_scores)
        print(f"\n  [Success] Saved marks for {student_id}.")
        self._display_report_card(student_id)

    def _enter_single_mark(self) -> None:
        student_id = prompt_validated("  Enter Student ID: ", validate_student_id)
        if student_id not in self.student_service.students:
            print(f"  [Not Found] No student found with ID '{student_id}'.")
            return
        subject = prompt_validated("  Subject Name: ", lambda v: validate_non_empty(v, "Subject", 2))
        score = prompt_validated("  Marks (0-100): ", validate_marks)
        sid, subj_name, val = self.performance_service.set_marks(student_id, subject, score)
        print(f"\n  [Success] Updated {sid} | {subj_name}: {val}/100.")

    def _view_report_card(self) -> None:
        student_id = prompt_validated("  Enter Student ID: ", validate_student_id)
        self._display_report_card(student_id)

    def _display_report_card(self, student_id: str) -> None:
        report = self.performance_service.get_report(student_id)
        if report is None:
            print(f"  No marks recorded yet for '{student_id}'.")
            return
        student_name = (
            self.student_service.students[student_id].full_name
            if student_id in self.student_service.students
            else "Unknown"
        )
        rows = [[subj, f"{score:.2f}", "100", "Pass" if score >= 40 else "Fail"] for subj, score in report["subjects"].items()]
        self.print_table(("Subject", "Marks", "Max", "Result"), rows, title=f"Report Card - {student_name} ({student_id})")
        print(f"\n  Total Marks : {report['total']:.2f} / {report['max_total']}")
        print(f"  Percentage  : {report['percentage']:.2f}%")
        print(f"  Grade       : {report['grade']} ({report['remark']})")
        print(f"  Status      : {report['status']}")
        print(f"  Strongest   : {report['highest_subject'][0]} ({report['highest_subject'][1]:.2f})")
        print(f"  Needs Focus : {report['lowest_subject'][0]} ({report['lowest_subject'][1]:.2f})")

    def _view_leaderboard(self) -> None:
        leaderboard = self.performance_service.get_leaderboard()
        rows: list[list[str]] = []
        for rank, report in enumerate(leaderboard, start=1):
            sid = report["student_id"]
            name = self.student_service.students[sid].full_name if sid in self.student_service.students else "-"
            rows.append([
                str(rank),
                sid,
                name,
                f"{report['total']:.1f}/{report['max_total']}",
                f"{report['percentage']:.2f}%",
                report["grade"],
                report["status"],
            ])
        self.print_table(("Rank", "ID", "Name", "Total", "Percent", "Grade", "Status"), rows, title="Student Performance Leaderboard")

    def _view_subject_analytics(self) -> None:
        averages = self.performance_service.get_subject_averages()
        rows = [[subj, f"{avg:.2f}%"] for subj, avg in averages.items()]
        self.print_table(("Subject", "Class Average"), rows, title="Subject-wise Performance Averages")

    # ------------------------------------------------------------------
    # 8. Search Student by ID (Full Profile View)
    # ------------------------------------------------------------------
    def handle_search_by_id(self) -> None:
        self.print_header("8. SEARCH STUDENT BY ID")
        student_id = prompt_validated("  Enter Student ID (e.g., STU001): ", validate_student_id)
        try:
            student = self.student_service.get_student(student_id)
        except RecordNotFoundError as error:
            print(f"  [Not Found] {error}")
            return

        print("\n  [Student Profile]")
        print(student.display_info())

        # Linked internship records
        internships = self.internship_service.get_student_internships(student_id)
        print("\n  [Internships]")
        if internships:
            for prog, info in internships:
                print(f"    - {prog.program_id}: {prog.title} | Status: {info['status']} | Enrolled: {info['enrolled_on']}")
        else:
            print("    - Not enrolled in any internship program.")

        # Attendance summary
        att_summary = self.attendance_service.calculate_summary(student_id)
        print("\n  [Attendance]")
        print(
            f"    Total Days: {att_summary['total_days']} | Present: {att_summary['present']} | "
            f"Late: {att_summary['late']} | Absent: {att_summary['absent']} | "
            f"Percentage: {att_summary['percentage']:.2f}%"
        )

        # Performance summary
        report = self.performance_service.get_report(student_id)
        print("\n  [Academic Performance]")
        if report:
            print(
                f"    Total: {report['total']:.2f}/{report['max_total']} | "
                f"Percentage: {report['percentage']:.2f}% | "
                f"Grade: {report['grade']} ({report['remark']})"
            )
        else:
            print("    - No marks recorded yet.")

    # ------------------------------------------------------------------
    # 9. File Storage, Reports & Activity Log
    # ------------------------------------------------------------------
    def handle_storage_and_reports(self) -> None:
        while True:
            self.print_header("9. DATA STORAGE & SYSTEM REPORTS")
            print("  1. System Dashboard Summary")
            print("  2. View JSON Storage File Status")
            print("  3. Save All Records Manually")
            print("  4. Reload All Records from JSON Files")
            print("  5. View Recent Activity Log")
            print("  0. Back to Main Menu")
            choice = prompt_choice("  Enter option: ", ("1", "2", "3", "4", "5", "0"))

            match choice:
                case "1":
                    self._show_dashboard()
                case "2":
                    statuses = get_storage_status(DATA_FILES)
                    rows = [
                        [s["filename"], "Yes" if s["exists"] else "No", f"{s['size_bytes']} B", s["last_modified"]]
                        for s in statuses
                    ]
                    self.print_table(("File", "Exists", "Size", "Last Modified"), rows, title="JSON Storage Status")
                case "3":
                    saved = (
                        self.student_service.save(),
                        self.internship_service.save(),
                        self.attendance_service.save(),
                        self.performance_service.save(),
                    )
                    if all(saved):
                        print("\n  [Success] All 4 JSON data files saved successfully.")
                        append_log("Manual save completed for all data files.")
                    else:
                        print("\n  [Warning] One or more files failed to save. Check error messages above.")
                case "4":
                    self.student_service.load()
                    self.internship_service.load()
                    self.attendance_service.load()
                    self.performance_service.load()
                    print("\n  [Success] Reloaded all records from data/*.json.")
                    append_log("Reloaded all data files from disk.")
                case "5":
                    logs = read_log(last_n=12)
                    print("\n  Recent Activity Log:")
                    if not logs:
                        print("    (No log entries yet.)")
                    else:
                        for entry in logs:
                            print(f"    {entry}")
                case "0":
                    return

    def _show_dashboard(self) -> None:
        total_students = len(self.student_service.students)
        total_programs = len(self.internship_service.programs)
        dist = self.student_service.get_course_distribution()
        leaderboard = self.performance_service.get_leaderboard()
        topper = f"{leaderboard[0]['student_id']} ({leaderboard[0]['percentage']:.2f}%)" if leaderboard else "N/A"
        low_att = list(self.attendance_service.iter_low_attendance(threshold=75.0))

        print("\n  System Overview:")
        print(f"    Total Registered Students  : {total_students}")
        print(f"    Total Internship Programs  : {total_programs}")
        print(f"    Students with Marks        : {len(leaderboard)}")
        print(f"    Top Performer              : {topper}")
        print(f"    Low Attendance Alerts      : {len(low_att)}")
        print("\n  Course-wise Distribution:")
        for course, count in dist.items():
            print(f"    - {course}: {count}")

    # ------------------------------------------------------------------
    # 10. Kaggle Dataset Explorer (data/raw/student_performance.csv)
    # ------------------------------------------------------------------
    def handle_kaggle_dataset(self) -> None:
        if not self.dataset_service.exists():
            self.print_header("10. KAGGLE DATASET EXPLORER")
            print(f"  [Not Found] Expected CSV at: {self.dataset_service.csv_path}")
            return

        while True:
            self.print_header("10. KAGGLE DATASET EXPLORER (1M STUDENT RECORDS)")
            print("  Source: data/raw/student_performance.csv (Read-Only Original)")
            print("  1. View Dataset Summary & Column Analysis (Cached JSON)")
            print("  2. View Records (Paginated)")
            print("  3. Search Record by Dataset Student ID (1 - 1,000,000)")
            print("  4. Filter Records (Grade / Score / Attendance / Study Hours)")
            print("  5. Top 10 Performers (Streaming Heapq)")
            print("  6. Lowest 10 Performers (Streaming Heapq)")
            print("  7. Grade Distribution & Attendance Bands")
            print("  8. Recompute Full Analysis from Raw CSV -> Save JSON")
            print("  0. Back to Main Menu")
            choice = prompt_choice("  Enter option: ", ("1", "2", "3", "4", "5", "6", "7", "8", "0"))

            match choice:
                case "1":
                    self._show_dataset_summary()
                case "2":
                    self._view_dataset_page()
                case "3":
                    self._search_dataset_id()
                case "4":
                    self._filter_dataset_records()
                case "5":
                    self._show_dataset_extremes(highest=True)
                case "6":
                    self._show_dataset_extremes(highest=False)
                case "7":
                    self._show_dataset_distributions()
                case "8":
                    print("\n  Scanning raw CSV and recomputing summary (may take ~30 seconds)...")
                    summary = self.dataset_service.analyze_and_cache_summary()
                    print(f"  [Success] Analyzed {summary['total_rows']:,} rows and updated data/dataset_summary.json.")
                case "0":
                    return

    def _format_dataset_rows(self, records: list[dict]) -> list[list[str]]:
        return [
            [
                str(r["student_id"]),
                f"{r['weekly_self_study_hours']:.1f}",
                f"{r['attendance_percentage']:.1f}%",
                f"{r['class_participation']:.1f}",
                f"{r['total_score']:.1f}",
                r["grade"],
            ]
            for r in records
        ]

    def _show_dataset_summary(self) -> None:
        summary = self.dataset_service.load_summary()
        print("\n  Dataset Metadata:")
        print(f"    File Location   : {summary['dataset_file']}")
        print(f"    File Size       : {summary['file_size_bytes']:,} bytes ({summary['file_size_mb']} MB)")
        print(f"    Total Rows      : {summary['total_rows']:,}")
        print(f"    Total Columns   : {summary['column_count']}")
        print(f"    Duplicate IDs   : {summary['duplicate_student_ids']:,}")
        print(f"    ID Range        : {summary['id_range']['min']} to {summary['id_range']['max']}")
        print(f"    SHA-256         : {summary['sha256'][:24]}...")
        print(f"    Cached On       : {summary['generated_on']}")

        col_rows = [
            [
                col,
                info["data_type"],
                f"{info['missing']:,}",
                str(info.get("min", "-")),
                str(info.get("max", "-")),
                str(info.get("mean", "-")),
            ]
            for col, info in summary["columns"].items()
        ]
        self.print_table(
            ("Column", "Type", "Missing", "Min", "Max", "Mean"),
            col_rows,
            title="Column Profile (All 1,000,000 Rows)",
        )

        corr = summary.get("correlations_with_total_score", {})
        print("\n  Pearson Correlation with total_score:")
        for feature, r_val in corr.items():
            print(f"    - {feature:<25}: r = {r_val:+.4f}")

    def _view_dataset_page(self) -> None:
        page = prompt_validated("  Enter page number [1]: ", lambda v: validate_positive_int(v, "Page", 1), default=1)
        page_size = prompt_validated(
            "  Rows per page (1-50) [15]: ",
            lambda v: validate_age(v, 1, 50),
            default=15,
        )
        rows = self.dataset_service.get_page(page=page, page_size=page_size)
        if not rows:
            print("  No records found on that page.")
            return
        self.print_table(
            ("ID", "Study Hrs/Wk", "Attendance", "Participation", "Score", "Grade"),
            self._format_dataset_rows(rows),
            title=f"Kaggle Dataset - Page {page} (showing {len(rows)} row(s))",
        )

    def _search_dataset_id(self) -> None:
        raw_id = prompt_validated(
            "  Enter Dataset Student ID (1-1000000): ",
            lambda v: validate_positive_int(v, "Student ID", 1),
        )
        try:
            record = self.dataset_service.search_by_id(raw_id)
        except (RecordNotFoundError, ValidationError) as error:
            print(f"  [Not Found] {error}")
            return

        print("\n  [Kaggle Dataset Record]")
        print(f"    Student ID              : {record['student_id']}")
        print(f"    Weekly Self-Study Hours : {record['weekly_self_study_hours']:.1f}")
        print(f"    Attendance Percentage   : {record['attendance_percentage']:.1f}%")
        print(f"    Class Participation     : {record['class_participation']:.1f} / 10")
        print(f"    Total Score             : {record['total_score']:.1f} / 100")
        print(f"    Grade                   : {record['grade']}")

        export_opt = input("\n  Export this record to JSON in data/exports/? (y/N): ").strip().lower()
        if export_opt == "y":
            out_path = self.dataset_service.export_records_to_json([record], label=f"student_{raw_id}")
            print(f"  [Success] Exported to {out_path}")

    def _filter_dataset_records(self) -> None:
        print("  Leave any filter blank to skip it.")
        grade = input("  Grade (A/B/C/D/F): ").strip().upper() or None
        min_score_raw = input("  Minimum Total Score (0-100): ").strip()
        min_att_raw = input("  Minimum Attendance % (0-100): ").strip()
        min_study_raw = input("  Minimum Weekly Study Hours: ").strip()
        try:
            min_score = float(min_score_raw) if min_score_raw else None
            min_att = float(min_att_raw) if min_att_raw else None
            min_study = float(min_study_raw) if min_study_raw else None
        except ValueError:
            print("  [Invalid Input] Numeric filters must be valid numbers.")
            return

        limit = prompt_validated(
            "  Max sample rows to display (1-50) [15]: ",
            lambda v: validate_age(v, 1, 50),
            default=15,
        )
        print("  Scanning dataset...")
        try:
            sample_rows, total_matches = self.dataset_service.filter_records(
                grade=grade,
                min_score=min_score,
                min_attendance=min_att,
                min_study_hours=min_study,
                limit=limit,
            )
        except ValidationError as error:
            print(f"  [Invalid Input] {error}")
            return

        self.print_table(
            ("ID", "Study Hrs/Wk", "Attendance", "Participation", "Score", "Grade"),
            self._format_dataset_rows(sample_rows),
            title=f"Filtered Results (Total Matches: {total_matches:,} | Showing First {len(sample_rows)})",
        )
        if sample_rows:
            export_opt = input("\n  Export displayed sample rows to JSON? (y/N): ").strip().lower()
            if export_opt == "y":
                out_path = self.dataset_service.export_records_to_json(sample_rows, label="filtered_sample")
                print(f"  [Success] Exported to {out_path}")

    def _show_dataset_extremes(self, highest: bool = True) -> None:
        label = "Top 10 Highest" if highest else "Bottom 10 Lowest"
        print(f"\n  Scanning dataset for {label} performers...")
        records = self.dataset_service.get_extreme_performers(count=10, highest=highest)
        self.print_table(
            ("ID", "Study Hrs/Wk", "Attendance", "Participation", "Score", "Grade"),
            self._format_dataset_rows(records),
            title=f"Kaggle Dataset - {label} Performers",
        )

    def _show_dataset_distributions(self) -> None:
        summary = self.dataset_service.load_summary()
        grade_rows = [
            [
                grade,
                f"{info['count']:,}",
                f"{info['percentage']:.2f}%",
                f"{info['avg_score']:.2f}",
                f"{info['avg_study_hours']:.2f}",
                f"{info['avg_attendance']:.2f}%",
                f"{info['avg_participation']:.2f}",
            ]
            for grade, info in summary["grade_distribution"].items()
        ]
        self.print_table(
            ("Grade", "Students", "Share", "Avg Score", "Avg Study", "Avg Attend", "Avg Part"),
            grade_rows,
            title="Grade Distribution & Average Metrics",
        )

        total = summary["total_rows"] or 1
        bands = summary["attendance_bands"]
        band_rows = [
            ["Below 75% (At Risk)", f"{bands['below_75']:,}", f"{(bands['below_75'] / total) * 100:.2f}%"],
            ["75% to 89.9%", f"{bands['75_to_89.9']:,}", f"{(bands['75_to_89.9'] / total) * 100:.2f}%"],
            ["90% to 100%", f"{bands['90_to_100']:,}", f"{(bands['90_to_100'] / total) * 100:.2f}%"],
        ]
        self.print_table(("Attendance Band", "Students", "Share"), band_rows, title="Attendance Band Breakdown")

    # ------------------------------------------------------------------
    # Main application loop
    # ------------------------------------------------------------------
    def run(self) -> None:
        """Start the interactive menu-driven loop."""
        while True:
            self.print_header("STUDENT & INTERNSHIP MANAGEMENT SYSTEM - DEVTECH IT SOLUTION")
            print("  1. Student Registration")
            print("  2. View Student Details")
            print("  3. Update Student Information")
            print("  4. Delete Student Record")
            print("  5. Internship Program Registration & Management")
            print("  6. Attendance Management")
            print("  7. Marks and Performance Management")
            print("  8. Search Student by ID")
            print("  9. File Storage, Reports & Activity Log")
            print(" 10. Kaggle Dataset Explorer (1,000,000 Records)")
            print("  0. Exit")
            print(SUB_LINE)

            choice = input("  Enter your choice (0-10): ").strip()
            match choice:
                case "1":
                    self.handle_register_student()
                case "2":
                    self.handle_view_students()
                case "3":
                    self.handle_update_student()
                case "4":
                    self.handle_delete_student()
                case "5":
                    self.handle_internships()
                case "6":
                    self.handle_attendance()
                case "7":
                    self.handle_performance()
                case "8":
                    self.handle_search_by_id()
                case "9":
                    self.handle_storage_and_reports()
                case "10":
                    self.handle_kaggle_dataset()
                case "0":
                    self.student_service.save()
                    self.internship_service.save()
                    self.attendance_service.save()
                    self.performance_service.save()
                    append_log("Application exited cleanly.")
                    print("\n  All data saved. Thank you for using the system. Goodbye!\n")
                    break
                case _:
                    print("\n  [Invalid Choice] Please enter a number from 0 to 10.")


def main() -> None:
    """Entry point with top-level exception safety."""
    try:
        app = ManagementApp()
        app.run()
    except (KeyboardInterrupt, EOFError):
        print("\n\n  Session interrupted. Exiting safely.")
        append_log("Application terminated via KeyboardInterrupt/EOF.", "WARN")


if __name__ == "__main__":
    main()
