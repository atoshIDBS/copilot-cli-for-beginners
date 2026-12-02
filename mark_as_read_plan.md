# Implementation Plan: Add "Mark as Read" CLI Command

## Problem Statement

The book app already has a `mark_as_read()` method in the `BookCollection` class,
but there's no CLI command to invoke it.
Users can't mark books as read from the command line interface.

## Approach

Add a new "markread" command to `book_app.py` that:

- Prompts the user for a book title
- Checks if the book exists and is unread
- Marks it as read using the existing `mark_as_read()` method
- Provides appropriate feedback messages

## Todos

1. **add-markread-handler** - Create `handle_markread()` function in `book_app.py` that prompts for title and calls `collection.mark_as_read()`
2. **update-help** - Update `show_help()` to include the new "markread" command
3. **wire-command** - Add "markread" command routing in `main()` function
4. **enhance-feedback** - Improve `mark_as_read()` in `books.py` to return status (not found, already read, or success)
5. **write-tests** - Add pytest tests for the new command handler in `tests/test_books.py`
6. **update-readme** - Update README.md to include "markread" in the command examples

## Dependencies

- **update-help** depends on **add-markread-handler** (need to know exact command signature)
- **wire-command** depends on **add-markread-handler** (need handler function to exist)
- **write-tests** depends on **enhance-feedback** (tests should verify all return states)

## Notes

- Keep the implementation consistent with existing command handlers (`handle_remove`, `handle_find`)
- Use the existing `find_book_by_title()` method for lookup
- Provide clear user feedback for:
  - Book not found
  - Book already marked as read
  - Successfully marked as read
- Consider case-insensitive title matching (already implemented in `find_book_by_title`)
