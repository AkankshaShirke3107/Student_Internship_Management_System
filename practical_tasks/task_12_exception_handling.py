"""Practical Task 12: Implement exception handling for invalid user inputs.

Concepts demonstrated:
- try, except, else, finally blocks
- Handling ValueError, ZeroDivisionError, IndexError, FileNotFoundError
- Custom exception class (NegativeMarksError)
"""


class NegativeMarksError(Exception):
    """Custom exception raised when negative marks are supplied."""


def safe_divide_marks(total_marks: str, subject_count: str) -> None:
    """Compute average marks safely with full try/except/else/finally flow."""
    print(f"\nInput -> Total: '{total_marks}', Subjects: '{subject_count}'")
    try:
        total = float(total_marks)
        count = int(subject_count)
        if total < 0:
            raise NegativeMarksError("Total marks cannot be negative.")
        average = total / count
    except ValueError:
        print("  [ValueError] Both inputs must be valid numbers (subjects must be an integer).")
    except ZeroDivisionError:
        print("  [ZeroDivisionError] Number of subjects cannot be zero.")
    except NegativeMarksError as error:
        print(f"  [NegativeMarksError] {error}")
    else:
        print(f"  [Success] Average Marks = {average:.2f}")
    finally:
        print("  [Finally] Calculation attempt completed.")


def demo_other_exceptions() -> None:
    """Show safe handling of IndexError and FileNotFoundError."""
    subjects = ["Python", "SQL", "HTML"]
    try:
        print(subjects[5])
    except IndexError:
        print("\n[IndexError] Requested subject index 5 does not exist (max index is 2).")

    try:
        with open("missing_demo_file.txt", mode="r", encoding="utf-8") as file:
            file.read()
    except FileNotFoundError:
        print("[FileNotFoundError] 'missing_demo_file.txt' was not found. Handled gracefully.")


def main() -> None:
    print("Task 12: Exception Handling Demonstration")
    # Demonstrate valid and invalid cases automatically first
    safe_divide_marks("420", "5")
    safe_divide_marks("abc", "5")
    safe_divide_marks("350", "0")
    safe_divide_marks("-50", "4")
    demo_other_exceptions()

    # Interactive test
    print("\n--- Try Your Own Input ---")
    total_raw = input("Enter total marks: ").strip()
    count_raw = input("Enter number of subjects: ").strip()
    safe_divide_marks(total_raw, count_raw)


if __name__ == "__main__":
    main()
