# Book App Review Checklist

Files reviewed: `book_app.py`, `books.py`, `utils.py`, `tests/test_books.py`, `README.md`, `pyproject.toml`

## 🔴 High Severity

- [ ] **Validation in `utils.py` is never used.** `book_app.py` calls `input()` directly in `handle_add`, so `get_book_details()` and its checks are dead code. Add a book with an empty author or any year (including negative) and it is saved. (`book_app.py:17-29`, `utils.py:34-77`)
- [ ] **`add_book` doesn't validate author or year.** Only the title is checked. It also stores the unstripped title. (`books.py:37-40`)
- [ ] **`load_books` crashes on malformed data.** It only catches `JSONDecodeError`. Valid JSON with a wrong shape raises `TypeError`/`KeyError`/`AttributeError` (for example a dict instead of a list, or a missing or extra field). (`books.py:24-27`)
- [ ] **Invalid years silently become `0`.** This applies to non-numeric, too-old, future and blank input, and `0` is then saved as real data. (`utils.py:52-72`, `book_app.py:24`)
- [ ] **`save_books` has no error handling.** A permission or disk error raises an `OSError` traceback. A crash mid-write can also corrupt `data.json`, because the write is not atomic. (`books.py:30-33`)
- [ ] **`DATA_FILE = "data.json"` is relative to the current directory.** Running the app from another folder reads or writes a different file. (`books.py:4`)
- [ ] **No `KeyboardInterrupt`/`EOFError` handling in `book_app.py`.** Ctrl+C, Ctrl+D or piped stdin (`echo | python book_app.py add`) prints a traceback. (`book_app.py:14-38`)
- [ ] **Loaded data isn't type-checked.** Hand-edited `data.json` with `"year": "1999"`, `"read": "yes"` or `null` values loads fine through `Book(**b)` and breaks later. (`books.py:24-27`)

## 🟠 Medium Severity

- [ ] **`handle_remove` always says "Book removed if it existed."** `remove_book()` returns a bool that is ignored. (`book_app.py:32-38`)
- [ ] **`mark_as_read` is not exposed in the CLI.** The menu and README advertise it, but there is no `read` command. (`book_app.py:60-75`, `utils.py:11`)
- [ ] **`print_menu` and `get_user_choice` are unused by the CLI.** The interactive menu flow and the `sys.argv` flow are two different designs. (`utils.py`)
- [ ] **Unknown commands exit with code 0.** Use `sys.exit(1)` so scripts can detect failure. (`book_app.py:77-79`)
- [ ] **`get_user_choice` returns `""` for both bad input and Ctrl+C/EOF.** A caller loop could spin forever on EOF. (`utils.py:15-34`)
- [ ] **Duplicate titles are allowed.** `find_book_by_title`, `remove_book` and `mark_as_read` only act on the first match. (`books.py:37-52`)
- [ ] **`print_books` catches a broad `Exception`.** That hides real bugs, and a failure partway through leaves partial output. (`utils.py:93-98`)
- [ ] **`find` with no results prints "No books in your collection."** That message is misleading. (`book_app.py:41-47`, `utils.py:84-86`)
- [ ] **`handle_remove`/`handle_find` accept empty strings.** An empty find returns nothing, and an empty remove is a pointless call. (`book_app.py:32-47`)
- [ ] **Text isn't normalized.** Inner whitespace (`"The   Hobbit"`), Unicode forms (`é` composed vs decomposed) and control characters or newlines aren't handled. Use `unicodedata.normalize("NFC", ...)` plus `casefold()`. (`books.py`, `book_app.py`)
- [ ] **No length cap on title or author.** A huge paste is stored and printed in full. (`books.py:37-40`)
- [ ] **`int()` is too lenient for years.** It accepts `"+1999"`, `"1_999"`, whitespace and non-ASCII digits. Decimals and `"2e3"` fail. Very large years are accepted in `book_app.py`. Use strict parsing. (`book_app.py:23-24`, `utils.py:55`)
- [ ] **`0` means both "unknown year" and "invalid input".** Use `None` for unknown. (`utils.py:48-72`)
- [ ] **`MIN_YEAR = 1000` rejects ancient works** such as the Epic of Gilgamesh. (`utils.py:4`)
- [ ] **Extra CLI arguments are silently ignored.** `python book_app.py add foo` just runs `add`. Empty (`""`) and `-h`/`--help` arguments aren't handled either. (`book_app.py:52-79`)
- [ ] **Test coverage is thin.** `utils.py` (apart from `get_user_choice`) and `book_app.py` have no tests. Missing cases for `books.py` are `find_by_author`, corrupted or malformed JSON, empty title, case-insensitive lookup and persistence across reloads. (`tests/`)

## 🟡 Low Severity

- [ ] **`CURRENT_YEAR = 2026` is hardcoded.** Use `datetime.now().year`. (`utils.py:3`)
- [ ] **Module-level `collection = BookCollection()` loads the file on import.** This makes testing harder. Create it in `main()` and pass it in. (`book_app.py:6`)
- [ ] **`handle_add` conflates `int()` and `add_book` errors in one `try`.** The message for a bad year is vague (`invalid literal for int()...`). (`book_app.py:23-29`)
- [ ] **No `KeyboardInterrupt`/`EOFError` handling in the `book_app.py` handlers.** (`book_app.py`)
- [ ] **Missing type hints.** Examples are `load_books`, `save_books`, `__init__`, all `handle_*` functions, `main`, and `print_books(books: List)`. Several functions also lack docstrings.
- [ ] **Case-insensitive matching uses `.lower()`.** `.casefold()` is more correct for non-ASCII text. (`books.py:46,72`)
- [ ] **Files are opened without `encoding="utf-8"`.** Non-ASCII titles can break on some platforms. (`books.py:21,31`)
- [ ] **Hardcoded menu options `("1".."5")` can drift from `print_menu`.** (`utils.py:11-31`)
- [ ] **`tests/test_books.py` uses a `sys.path.insert` hack.** Configure `pythonpath` in `pyproject.toml` instead. (`tests/test_books.py:1-3`)
- [ ] **`find_by_author` requires an exact match.** `"Tolkien"` won't find `"J.R.R. Tolkien"`. Consider partial matching. (`books.py:72`)
- [ ] **`show_help` hardcodes the command list,** which can drift from the dispatch. (`book_app.py:50-58`)
- [ ] **No docstrings on the `handle_*` functions.** (`book_app.py`)
- [ ] **Remove by title with duplicates removes only the first match** without telling the user. (`books.py:61-68`)
- [ ] **Concurrent app instances overwrite each other's saves** (last write wins). (`books.py:30-33`)

## 🔵 Docs / Housekeeping

- [ ] The README lists `data.json` as "Sample book data", but the file doesn't exist.
- [ ] The README "Files" and "Running" sections omit the `mark as read` flow and the interactive menu.
- [ ] The README is intentionally rough, as the course asks readers to improve it with Copilot CLI. Leave it as is unless that exercise is done.
- [ ] `pyproject.toml` has no pytest config (`testpaths`, `pythonpath`) and no lint/type-check tooling.
- [ ] `.venv/`, `.pytest_cache/` and `__pycache__/` are in the project folder. Confirm they are gitignored.

## Summary

| Severity | Count |
|----------|-------|
| 🔴 High | 8 |
| 🟠 Medium | 16 |
| 🟡 Low | 15 |
| 🔵 Docs | 5 |

Suggested fix order: wire `get_book_details()` into `handle_add`, harden `add_book` and `load_books`, strict year parsing, interrupt/EOF handling, then the real result for `remove`, then tests.
