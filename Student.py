
students = {}
attendance = {}

def add_student():
    sid = input("Enter Student ID: ")
    name = input("Enter Name: ")
    age = input("Enter Age: ")
    course = input("Enter Course: ")

    students[sid] = {
        "name": name,
        "age": age,
        "course": course
    }

    print("Student added successfully!")

def view_students():
    if not students:
        print("No student records found.")
    else:
        for sid, details in students.items():
            print("ID:", sid)
            print("Name:", details["name"])
            print("Age:", details["age"])
            print("Course:", details["course"])
            print()

def search_student():
    sid = input("Enter Student ID: ")

    if sid in students:
        print(students[sid])
    else:
        print("Student not found.")

def update_student():
    sid = input("Enter Student ID: ")

    if sid in students:
        students[sid]["name"] = input("Enter New Name: ")
        students[sid]["age"] = input("Enter New Age: ")
        students[sid]["course"] = input("Enter New Course: ")
        print("Student updated successfully!")
    else:
        print("Student not found.")

def delete_student():
    sid = input("Enter Student ID: ")

    if sid in students:
        del students[sid]
        attendance.pop(sid, None)
        print("Student deleted successfully!")
    else:
        print("Student not found.")

def mark_attendance():
    sid = input("Enter Student ID: ")

    if sid in students:
        status = input("Enter Attendance (Present/Absent): ").capitalize()

        if status in ["Present", "Absent"]:
            attendance.setdefault(sid, []).append(status)
            print("Attendance marked successfully!")
        else:
            print("Invalid attendance status.")
    else:
        print("Student not found.")

def view_attendance():
    sid = input("Enter Student ID: ")

    if sid in attendance:
        print("Attendance of", students[sid]["name"])
        for i, status in enumerate(attendance[sid], 1):
            print("Day", i, ":", status)
    else:
        print("No attendance records found.")

while True:
    print("\nSTUDENT MANAGEMENT SYSTEM")
    print("1. Add Student")
    print("2. View Students")
    print("3. Search Student")
    print("4. Update Student")
    print("5. Delete Student")
    print("6. Mark Attendance")
    print("7. View Attendance")
    print("8. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        add_student()
    elif choice == "2":
        view_students()
    elif choice == "3":
        search_student()
    elif choice == "4":
        update_student()
    elif choice == "5":
        delete_student()
    elif choice == "6":
        mark_attendance()
    elif choice == "7":
        view_attendance()
    elif choice == "8":
        print("Thank you!")
        break
    else:
        print("Invalid choice!")
