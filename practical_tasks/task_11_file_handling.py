"""Practical Task 11: Store and retrieve student records using file handling.

Concepts demonstrated:
- File handling modes: write ('w'), read ('r'), append ('a')
- JSON file operations (json.dump and json.load)
- Exception handling with try, except, else, finally
"""

import json
import os
import tempfile

# Use a dedicated temporary folder so running this task never touches main data/
DEMO_DIR = os.path.join(tempfile.gettempdir(), "devtech_task11_demo")
TEXT_FILE = os.path.join(DEMO_DIR, "students_records.txt")
JSON_FILE = os.path.join(DEMO_DIR, "students_records.json")


def demo_text_file_handling() -> None:
    """Demonstrate write ('w'), append ('a'), and read ('r') modes."""
    os.makedirs(DEMO_DIR, exist_ok=True)
    initial_records = [
        "STU001 | Aarav Kulkarni | Full Stack Development",
        "STU002 | Priya Deshmukh | Python Programming",
    ]

    # 1. Write mode ('w') creates or overwrites the file
    with open(TEXT_FILE, mode="w", encoding="utf-8") as file:
        for line in initial_records:
            file.write(line + "\n")
    print(f"[Write 'w'] Wrote {len(initial_records)} records to {os.path.basename(TEXT_FILE)}")

    # 2. Append mode ('a') adds new data at the end without erasing existing lines
    with open(TEXT_FILE, mode="a", encoding="utf-8") as file:
        file.write("STU003 | Rohan Patil | Data Science\n")
    print("[Append 'a'] Appended 1 new student record.")

    # 3. Read mode ('r') retrieves stored records
    print("\n[Read 'r'] Retrieved text file contents:")
    file_handle = None
    try:
        file_handle = open(TEXT_FILE, mode="r", encoding="utf-8")
        content = file_handle.read()
    except FileNotFoundError:
        print("  File not found!")
    else:
        for line in content.strip().splitlines():
            print(f"  {line}")
    finally:
        if file_handle is not None:
            file_handle.close()


def demo_json_file_handling() -> None:
    """Demonstrate storing and loading structured records using JSON."""
    records = [
        {"id": "STU001", "name": "Aarav Kulkarni", "marks": 90.0},
        {"id": "STU002", "name": "Priya Deshmukh", "marks": 82.5},
    ]

    with open(JSON_FILE, mode="w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)
    print(f"\n[JSON Write] Saved structured records to {os.path.basename(JSON_FILE)}")

    with open(JSON_FILE, mode="r", encoding="utf-8") as file:
        loaded_records = json.load(file)
    print("[JSON Read] Retrieved structured records:")
    for item in loaded_records:
        print(f"  ID: {item['id']} | Name: {item['name']} | Marks: {item['marks']}")


def main() -> None:
    print("Task 11: File Handling (Write, Append, Read & JSON)")
    demo_text_file_handling()
    demo_json_file_handling()
    print(f"\nDemo files stored in: {DEMO_DIR}")


if __name__ == "__main__":
    main()
