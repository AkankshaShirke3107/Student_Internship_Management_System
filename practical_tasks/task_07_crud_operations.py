"""Practical Task 7: Perform CRUD operations using Python lists and dictionaries.

Concepts demonstrated:
- Lists and list methods (.append(), .remove(), .copy())
- Dictionaries and dictionary methods (.get(), .update(), .pop(), .items())
- List & dictionary comprehensions
- Create, Read, Update, Delete (CRUD) workflow
"""


def create_student(records: list[dict], student_id: str, name: str, course: str) -> bool:
    """CREATE: Add a new student dictionary if the ID is unique."""
    existing_ids = {rec["id"] for rec in records}  # Set comprehension
    if student_id in existing_ids:
        print(f"  [Duplicate] Student ID '{student_id}' already exists.")
        return False
    records.append({"id": student_id, "name": name, "course": course})
    print(f"  [Created] {student_id} - {name}")
    return True


def read_students(records: list[dict]) -> None:
    """READ: Display all student records from the list."""
    print("\n  --- Current Student Records ---")
    if not records:
        print("  (No records found.)")
        return
    for index, student in enumerate(records, start=1):
        print(f"  {index}. ID: {student.get('id')} | Name: {student.get('name')} | Course: {student.get('course')}")


def update_student(records: list[dict], student_id: str, **updates) -> bool:
    """UPDATE: Modify matching student dictionary using .update()."""
    for student in records:
        if student["id"] == student_id:
            clean_updates = {k: v for k, v in updates.items() if v is not None}
            student.update(clean_updates)
            print(f"  [Updated] {student_id} -> {student}")
            return True
    print(f"  [Not Found] Student ID '{student_id}' not found.")
    return False


def delete_student(records: list[dict], student_id: str) -> bool:
    """DELETE: Remove a student dictionary from the list."""
    for student in records:
        if student["id"] == student_id:
            records.remove(student)
            print(f"  [Deleted] Removed {student_id} ({student['name']})")
            return True
    print(f"  [Not Found] Student ID '{student_id}' not found.")
    return False


def main() -> None:
    print("Task 7: CRUD Operations with Lists and Dictionaries")
    students: list[dict] = []

    print("\n1. CREATE Operations:")
    create_student(students, "STU001", "Aarav Kulkarni", "Full Stack Development")
    create_student(students, "STU002", "Priya Deshmukh", "Python Programming")
    create_student(students, "STU003", "Rohan Patil", "Data Science")
    create_student(students, "STU001", "Duplicate Entry", "Web Development")  # Duplicate check

    print("\n2. READ Operations:")
    read_students(students)

    print("\n3. UPDATE Operation:")
    update_student(students, "STU002", course="Full Stack Development")

    print("\n4. DELETE Operation:")
    delete_student(students, "STU003")

    print("\n5. Final Records After CRUD:")
    read_students(students)

    # Bonus: dictionary comprehension summary
    id_to_name = {s["id"]: s["name"] for s in students}
    print(f"\nID-to-Name Mapping (dict comprehension): {id_to_name}")


if __name__ == "__main__":
    main()
