import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from utils import get_book_details, MIN_YEAR, CURRENT_YEAR


@pytest.fixture
def fake_input(monkeypatch):
    """Feed the given answers to input(), one per prompt."""
    def _set(*answers):
        replies = iter(answers)
        monkeypatch.setattr("builtins.input", lambda _prompt="": next(replies))
    return _set


class TestValidInput:
    def test_returns_title_author_year(self, fake_input):
        fake_input("Dune", "Frank Herbert", "1965")

        assert get_book_details() == ("Dune", "Frank Herbert", 1965)

    def test_strips_surrounding_whitespace(self, fake_input):
        fake_input("  Dune  ", "\tFrank Herbert ", " 1965 ")

        assert get_book_details() == ("Dune", "Frank Herbert", 1965)

    @pytest.mark.parametrize("year", [MIN_YEAR, CURRENT_YEAR])
    def test_boundary_years_accepted(self, fake_input, year):
        fake_input("Book", "Author", str(year))

        assert get_book_details()[2] == year


class TestEmptyStrings:
    @pytest.mark.parametrize("title", ["", "   ", "\t"])
    def test_empty_title_returns_none(self, fake_input, title, capsys):
        fake_input(title)

        assert get_book_details() is None
        assert "title cannot be empty" in capsys.readouterr().out

    @pytest.mark.parametrize("author", ["", "   ", "\t"])
    def test_empty_author_returns_none(self, fake_input, author, capsys):
        fake_input("Dune", author)

        assert get_book_details() is None
        assert "Author name cannot be empty" in capsys.readouterr().out

    @pytest.mark.parametrize("year", ["", "   "])
    def test_empty_year_defaults_to_zero(self, fake_input, year, capsys):
        fake_input("Dune", "Frank Herbert", year)

        assert get_book_details() == ("Dune", "Frank Herbert", 0)
        assert "No year entered" in capsys.readouterr().out

    def test_empty_title_does_not_prompt_for_more(self, fake_input):
        fake_input("")  # a second input() call would raise StopIteration

        assert get_book_details() is None


class TestInvalidYear:
    @pytest.mark.parametrize(
        "year",
        ["abc", "19x5", "1965.5", "2e3", "1,965", "nineteen", "--5", "!@#"],
    )
    def test_non_numeric_defaults_to_zero(self, fake_input, year, capsys):
        fake_input("Dune", "Frank Herbert", year)

        assert get_book_details() == ("Dune", "Frank Herbert", 0)
        assert "not a valid year" in capsys.readouterr().out

    @pytest.mark.parametrize("year", ["-1", "-500", "0", "999", "1"])
    def test_too_old_defaults_to_zero(self, fake_input, year, capsys):
        fake_input("Dune", "Frank Herbert", year)

        assert get_book_details()[2] == 0
        assert "too old" in capsys.readouterr().out

    @pytest.mark.parametrize("year", [str(CURRENT_YEAR + 1), "9999", "99999999999999999999"])
    def test_future_defaults_to_zero(self, fake_input, year, capsys):
        fake_input("Dune", "Frank Herbert", year)

        assert get_book_details()[2] == 0
        assert "in the future" in capsys.readouterr().out

    def test_title_and_author_kept_when_year_invalid(self, fake_input):
        fake_input("Dune", "Frank Herbert", "abc")

        title, author, _ = get_book_details()

        assert (title, author) == ("Dune", "Frank Herbert")

    @pytest.mark.parametrize("year, expected", [("+1965", 1965), ("1_965", 1965)])
    def test_lenient_int_formats_currently_accepted(self, fake_input, year, expected):
        fake_input("Dune", "Frank Herbert", year)

        assert get_book_details()[2] == expected


class TestLongTitles:
    @pytest.mark.parametrize("length", [255, 1000, 100_000])
    def test_long_title_returned_unchanged(self, fake_input, length):
        title = "A" * length
        fake_input(title, "Author", "2000")

        assert get_book_details()[0] == title

    def test_long_title_with_padding_is_stripped(self, fake_input):
        fake_input("  " + "B" * 500 + "  ", "Author", "2000")

        assert get_book_details()[0] == "B" * 500

    def test_long_title_with_internal_spaces_preserved(self, fake_input):
        title = " ".join(["word"] * 200)
        fake_input(title, "Author", "2000")

        assert get_book_details()[0] == title


class TestSpecialCharactersInAuthor:
    @pytest.mark.parametrize(
        "author",
        [
            "J.R.R. Tolkien",
            "Gabriel García Márquez",
            "Chimamanda Ngozi Adichie",
            "Patrick O'Brian",
            "Jean-Paul Sartre",
            "Dr. Seuss",
            "村上春樹",
            "Fyodor Достоевский",
            "Ursula K. Le Guin (editor)",
            "Author, Jr.",
            'The "Great" Author',
            "Author & Co.",
            "<script>alert(1)</script>",
            "'; DROP TABLE books;--",
            "Emoji Author 📚",
            "Back\\slash",
        ],
    )
    def test_special_characters_preserved(self, fake_input, author):
        fake_input("Title", author, "2000")

        assert get_book_details() == ("Title", author, 2000)

    def test_internal_whitespace_is_not_normalized(self, fake_input):
        fake_input("Title", "First   Last", "2000")

        assert get_book_details()[1] == "First   Last"


class TestInterruptedInput:
    @pytest.mark.parametrize(
        "error, message",
        [
            (KeyboardInterrupt, "Input cancelled by user."),
            (EOFError, "End of input reached."),
        ],
    )
    @pytest.mark.parametrize("fail_at", [0, 1, 2])
    def test_interrupt_at_any_prompt_returns_none(
        self, monkeypatch, capsys, error, message, fail_at
    ):
        answers = iter(["Dune", "Frank Herbert", "1965"])
        calls = {"n": 0}

        def fake(_prompt=""):
            if calls["n"] == fail_at:
                raise error()
            calls["n"] += 1
            return next(answers)

        monkeypatch.setattr("builtins.input", fake)

        assert get_book_details() is None
        assert message in capsys.readouterr().out
