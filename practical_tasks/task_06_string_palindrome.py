"""Practical Task 6: Reverse a string and check whether it is a palindrome.

Concepts demonstrated:
- String slicing ([::-1]) and manual reversal with a loop
- String methods (.strip(), .lower(), .isalnum(), .join())
- Conditional statements
"""


def reverse_with_loop(text: str) -> str:
    """Reverse a string manually without slicing."""
    reversed_chars = ""
    for char in text:
        reversed_chars = char + reversed_chars
    return reversed_chars


def is_palindrome(text: str) -> bool:
    """Check palindrome status ignoring case, spaces, and punctuation."""
    cleaned = "".join(ch.lower() for ch in text if ch.isalnum())
    return cleaned == cleaned[::-1] and len(cleaned) > 0


def main() -> None:
    print("Task 6: String Reversal and Palindrome Checker")
    user_text = input("Enter a word or phrase: ").strip()
    if not user_text:
        print("[Invalid Input] Please enter a non-empty string.")
        return

    reversed_slice = user_text[::-1]
    reversed_loop = reverse_with_loop(user_text)

    print(f"\nOriginal String       : {user_text}")
    print(f"Reversed (slicing)    : {reversed_slice}")
    print(f"Reversed (for loop)   : {reversed_loop}")
    print(f"Character Count       : {len(user_text)}")

    if is_palindrome(user_text):
        print("Palindrome Check      : YES, it is a palindrome!")
    else:
        print("Palindrome Check      : NO, it is not a palindrome.")


if __name__ == "__main__":
    main()
