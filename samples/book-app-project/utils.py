from typing import Tuple, List, Optional

from books import Book

CURRENT_YEAR = 2026
MIN_YEAR = 1000


def print_menu() -> None:
    print("\n📚 Book Collection App")
    print("1. Add a book")
    print("2. List books")
    print("3. Mark book as read")
    print("4. Remove a book")
    print("5. Exit")


def get_user_choice() -> str:
    """Get and validate user's menu choice."""
    try:
        choice = input("Choose an option (1-5): ").strip()
    except KeyboardInterrupt:
        print("\n⚠️  Input cancelled by user.")
        return ""
    except EOFError:
        print("\n⚠️  End of input reached.")
        return ""

    if not choice:
        print("⚠️  No input received. Please enter a number between 1-5.")
        return ""

    if choice not in ("1", "2", "3", "4", "5"):
        print(f"⚠️  Invalid choice '{choice}'. Please select a number between 1-5.")
        return ""

    return choice


def get_book_details() -> Optional[Tuple[str, str, int]]:
    """Get book details from user input with validation."""
    try:
        # Get and validate title
        title = input("Enter book title: ").strip()
        if not title:
            print("❌ Error: Book title cannot be empty.")
            return None

        # Get and validate author
        author = input("Enter author: ").strip()
        if not author:
            print("❌ Error: Author name cannot be empty.")
            return None

        # Get and validate year
        year_input = input("Enter publication year: ").strip()

        if not year_input:
            print("⚠️  No year entered. Defaulting to 0.")
            year = 0
        else:
            try:
                year = int(year_input)

                # Validate year is in a reasonable range
                if year < MIN_YEAR:
                    print(f"⚠️  Year {year} is too old (before {MIN_YEAR}). Defaulting to 0.")
                    year = 0
                elif year > CURRENT_YEAR:
                    print(f"⚠️  Year {year} is in the future (after {CURRENT_YEAR}). Defaulting to 0.")
                    year = 0

            except ValueError:
                print(f"⚠️  '{year_input}' is not a valid year. Defaulting to 0.")
                year = 0

        return title, author, year

    except KeyboardInterrupt:
        print("\n\n⚠️  Input cancelled by user.")
        return None
    except EOFError:
        print("\n\n⚠️  End of input reached.")
        return None


def print_books(books: List[Book]) -> None:
    """Display all books in the collection."""
    if not books:
        print("No books in your collection.")
        return

    print("\nYour Books:")
    try:
        for index, book in enumerate(books, start=1):
            status = "✅ Read" if book.read else "📖 Unread"
            print(f"{index}. {book.title} by {book.author} ({book.year}) - {status}")
    except AttributeError as e:
        print(f"❌ Error: Invalid book data format - {e}")
    except Exception as e:
        print(f"❌ Unexpected error while displaying books: {e}")
