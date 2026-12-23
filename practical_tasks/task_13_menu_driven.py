"""Practical Task 13: Create a menu-driven application using functions and loops.

Concepts demonstrated:
- while loop for continuous menu execution
- Functions for modular menu actions
- match-case statement for routing choices
- break and continue keywords
"""


def add_item(items: list[str]) -> None:
    task = input("  Enter task title: ").strip()
    if not task:
        print("  [Invalid] Task title cannot be empty.")
        return
    items.append(task)
    print(f"  [Added] '{task}'")


def view_items(items: list[str]) -> None:
    if not items:
        print("  (No tasks yet.)")
        return
    print("\n  --- Study Task List ---")
    for index, task in enumerate(items, start=1):
        print(f"  {index}. {task}")


def remove_item(items: list[str]) -> None:
    view_items(items)
    if not items:
        return
    raw = input("  Enter task number to remove: ").strip()
    try:
        idx = int(raw) - 1
        if idx < 0 or idx >= len(items):
            raise IndexError
    except (ValueError, IndexError):
        print("  [Invalid] Please enter a valid task number.")
        return
    removed = items.pop(idx)
    print(f"  [Removed] '{removed}'")


def show_menu() -> None:
    print("\n=== Student Study Task Manager (Menu-Driven Demo) ===")
    print("1. Add Task")
    print("2. View Tasks")
    print("3. Remove Task")
    print("4. Count Tasks")
    print("0. Exit")


def main() -> None:
    tasks: list[str] = ["Review Python OOP", "Practice File Handling"]

    while True:
        show_menu()
        choice = input("Enter choice (0-4): ").strip()
        if not choice:
            continue

        match choice:
            case "1":
                add_item(tasks)
            case "2":
                view_items(tasks)
            case "3":
                remove_item(tasks)
            case "4":
                print(f"  Total tasks pending: {len(tasks)}")
            case "0":
                print("  Exiting Task Manager. Goodbye!")
                break
            case _:
                print("  [Invalid Choice] Please choose between 0 and 4.")


if __name__ == "__main__":
    main()
