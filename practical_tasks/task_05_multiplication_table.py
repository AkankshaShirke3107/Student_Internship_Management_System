"""Practical Task 5: Generate multiplication tables using loops.

Concepts demonstrated:
- for loop with range()
- while loop
- Nested loops (table grid)
- Input validation
"""


def print_single_table_for(number: int, limit: int = 10) -> None:
    """Print multiplication table using a for loop and range()."""
    print(f"\n--- Multiplication Table of {number} (for loop) ---")
    for multiplier in range(1, limit + 1):
        print(f"  {number} x {multiplier:2d} = {number * multiplier}")


def print_single_table_while(number: int, limit: int = 10) -> None:
    """Print multiplication table using a while loop."""
    print(f"\n--- First 5 Multiples of {number} (while loop) ---")
    count = 1
    while count <= min(limit, 5):
        print(f"  {number} x {count:2d} = {number * count}")
        count += 1


def print_table_grid(start: int, end: int, limit: int = 5) -> None:
    """Print a compact multiplication grid using nested loops."""
    print(f"\n--- Multiplication Grid ({start} to {end}) [nested loops] ---")
    for row in range(start, end + 1):
        line_parts = [f"{row * col:4d}" for col in range(1, limit + 1)]
        print(f"  {row:2d} | " + "".join(line_parts))


def main() -> None:
    print("Task 5: Multiplication Table Generator")
    try:
        number = int(input("Enter the number for the table: ").strip())
        limit_raw = input("Enter limit [10]: ").strip() or "10"
        limit = int(limit_raw)
        if limit <= 0:
            raise ValueError("Limit must be positive.")
    except ValueError:
        print("[Invalid Input] Please enter valid positive integers.")
        return

    print_single_table_for(number, limit)
    print_single_table_while(number, limit)
    print_table_grid(1, 5, limit=5)


if __name__ == "__main__":
    main()
