"""Practical Task 2: Perform arithmetic and comparison operations.

Concepts demonstrated:
- Arithmetic operators (+, -, *, /, //, %, **)
- Comparison operators (==, !=, >, <, >=, <=)
- Logical operators (and, or, not)
- Exception handling for division by zero and invalid numbers
"""


def arithmetic_operations(num1: float, num2: float) -> None:
    """Display results of all standard arithmetic operations."""
    print("\n--- Arithmetic Operations ---")
    print(f"{num1} + {num2}  = {num1 + num2}")
    print(f"{num1} - {num2}  = {num1 - num2}")
    print(f"{num1} * {num2}  = {num1 * num2}")
    print(f"{num1} ** {num2} = {num1 ** num2}")

    if num2 != 0:
        print(f"{num1} / {num2}  = {num1 / num2:.4f}")
        print(f"{num1} // {num2} = {num1 // num2}")
        print(f"{num1} % {num2}  = {num1 % num2}")
    else:
        print("Division, floor division, and modulus skipped (cannot divide by zero).")


def comparison_operations(num1: float, num2: float) -> None:
    """Display results of comparison and logical operations."""
    print("\n--- Comparison Operations ---")
    print(f"{num1} == {num2} : {num1 == num2}")
    print(f"{num1} != {num2} : {num1 != num2}")
    print(f"{num1} > {num2}  : {num1 > num2}")
    print(f"{num1} < {num2}  : {num1 < num2}")
    print(f"{num1} >= {num2} : {num1 >= num2}")
    print(f"{num1} <= {num2} : {num1 <= num2}")

    print("\n--- Logical Operations ---")
    print(f"Both positive (num1 > 0 and num2 > 0) : {num1 > 0 and num2 > 0}")
    print(f"At least one > 10 (or)                : {num1 > 10 or num2 > 10}")
    print(f"Not equal (not (num1 == num2))        : {not (num1 == num2)}")


def main() -> None:
    print("Task 2: Arithmetic and Comparison Operations")
    try:
        first = float(input("Enter first number: ").strip())
        second = float(input("Enter second number: ").strip())
    except ValueError:
        print("[Invalid Input] Please enter valid numeric values.")
        return

    arithmetic_operations(first, second)
    comparison_operations(first, second)


if __name__ == "__main__":
    main()
