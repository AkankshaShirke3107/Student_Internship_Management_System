"""Practical Task 4: Find the largest among three numbers.

Concepts demonstrated:
- Nested if statements and logical/comparison operators
- Detecting ties cleanly
- Comparison with built-in max()
"""


def find_largest(a: float, b: float, c: float) -> float:
    """Find the largest of three numbers using nested if statements."""
    if a >= b:
        if a >= c:
            return a
        else:
            return c
    else:
        if b >= c:
            return b
        else:
            return c


def main() -> None:
    print("Task 4: Find the Largest Among Three Numbers")
    try:
        num1 = float(input("Enter first number : ").strip())
        num2 = float(input("Enter second number: ").strip())
        num3 = float(input("Enter third number : ").strip())
    except ValueError:
        print("[Invalid Input] Please enter valid numbers.")
        return

    largest = find_largest(num1, num2, num3)
    if num1 == num2 == num3:
        print(f"\nAll three numbers are equal ({largest}).")
    else:
        print(f"\nThe largest number among ({num1}, {num2}, {num3}) is: {largest}")
        print(f"Verified with built-in max(): {max(num1, num2, num3)}")


if __name__ == "__main__":
    main()
