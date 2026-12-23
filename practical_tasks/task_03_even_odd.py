"""Practical Task 3: Check whether a number is even or odd.

Concepts demonstrated:
- if, elif, else and nested if statements
- Modulus operator (%)
- Input validation with try/except
"""


def classify_number(number: int) -> tuple[str, str]:
    """Return parity (Even/Odd) and sign (Positive/Negative/Zero) for an integer."""
    parity = "Even" if number % 2 == 0 else "Odd"

    if number == 0:
        sign = "Zero"
    else:
        if number > 0:
            sign = "Positive"
        else:
            sign = "Negative"
    return parity, sign


def main() -> None:
    print("Task 3: Even or Odd Checker")
    raw_value = input("Enter an integer: ").strip()
    try:
        number = int(raw_value)
    except ValueError:
        print(f"[Invalid Input] '{raw_value}' is not a valid integer.")
        return

    parity, sign = classify_number(number)
    print(f"\nResult: {number} is an {parity} number ({sign}).")


if __name__ == "__main__":
    main()
