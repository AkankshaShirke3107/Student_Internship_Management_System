"""Practical Task 1: Display personal information using variables.

Concepts demonstrated:
- Variables and Python data types (str, int, float, bool, list)
- Type casting (int, float, str)
- input() and print() with f-strings
- type() built-in function
"""


def display_personal_info(
    full_name: str,
    age: int,
    height_cm: float,
    city: str,
    department: str,
    is_student: bool,
    skills: list[str],
) -> None:
    """Print formatted personal details along with each variable's data type."""
    print("\n" + "=" * 52)
    print("         PERSONAL INFORMATION CARD")
    print("=" * 52)
    print(f"Full Name   : {full_name}  ({type(full_name).__name__})")
    print(f"Age         : {age} years  ({type(age).__name__})")
    print(f"Height      : {height_cm:.1f} cm  ({type(height_cm).__name__})")
    print(f"City        : {city}  ({type(city).__name__})")
    print(f"Department  : {department}  ({type(department).__name__})")
    print(f"Is Student  : {is_student}  ({type(is_student).__name__})")
    print(f"Skills      : {', '.join(skills)}  ({type(skills).__name__})")
    print("=" * 52)


def main() -> None:
    print("Task 1: Personal Information Using Variables")
    print("(Press Enter on any prompt to use the sample value.)\n")

    name = input("Enter Full Name [Aarav Kulkarni]: ").strip() or "Aarav Kulkarni"
    age_raw = input("Enter Age [21]: ").strip() or "21"
    height_raw = input("Enter Height in cm [174.5]: ").strip() or "174.5"
    city = input("Enter City [Pune]: ").strip() or "Pune"
    department = input("Enter Department [Full Stack Development]: ").strip() or "Full Stack Development"
    student_raw = (input("Are you a student? (yes/no) [yes]: ").strip() or "yes").lower()
    skills_raw = input("Enter skills separated by comma [Python, HTML, SQL]: ").strip() or "Python, HTML, SQL"

    # Explicit type casting from string input to int, float, bool, and list
    try:
        age = int(age_raw)
        height_cm = float(height_raw)
    except ValueError:
        print("\n[Error] Age must be an integer and height must be a number.")
        return

    is_student = student_raw in ("yes", "y", "true", "1")
    skills = [skill.strip() for skill in skills_raw.split(",") if skill.strip()]

    display_personal_info(name, age, height_cm, city, department, is_student, skills)
    print(f"Type casting check -> age as str: '{str(age)}', height as int: {int(height_cm)}")


if __name__ == "__main__":
    main()
