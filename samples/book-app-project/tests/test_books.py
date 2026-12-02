import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import books
from books import BookCollection
from utils import get_user_choice


@pytest.fixture(autouse=True)
def use_temp_data_file(tmp_path, monkeypatch):
    """Use a temporary data file for each test."""
    temp_file = tmp_path / "data.json"
    temp_file.write_text("[]")
    monkeypatch.setattr(books, "DATA_FILE", str(temp_file))


def test_add_book():
    collection = BookCollection()
    initial_count = len(collection.books)
    collection.add_book("1984", "George Orwell", 1949)
    assert len(collection.books) == initial_count + 1
    book = collection.find_book_by_title("1984")
    assert book is not None
    assert book.author == "George Orwell"
    assert book.year == 1949
    assert book.read is False

def test_mark_book_as_read():
    collection = BookCollection()
    collection.add_book("Dune", "Frank Herbert", 1965)
    result = collection.mark_as_read("Dune")
    assert result is True
    book = collection.find_book_by_title("Dune")
    assert book.read is True

def test_mark_book_as_read_invalid():
    collection = BookCollection()
    result = collection.mark_as_read("Nonexistent Book")
    assert result is False

def test_remove_book():
    collection = BookCollection()
    collection.add_book("The Hobbit", "J.R.R. Tolkien", 1937)
    result = collection.remove_book("The Hobbit")
    assert result is True
    book = collection.find_book_by_title("The Hobbit")
    assert book is None

def test_remove_book_invalid():
    collection = BookCollection()
    result = collection.remove_book("Nonexistent Book")
    assert result is False


class TestGetUserChoice:
    """Tests for get_user_choice."""

    def test_returns_valid_choice(self, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: " 2 ")

        assert get_user_choice() == "2"

    @pytest.mark.parametrize("value", ["", "   ", "0", "6", "add", "1.0"])
    def test_rejects_empty_and_invalid_choices(self, monkeypatch, value, capsys):
        monkeypatch.setattr("builtins.input", lambda _: value)

        assert get_user_choice() == ""
        assert "Please" in capsys.readouterr().out

    @pytest.mark.parametrize(
        "error, expected_message",
        [
            (KeyboardInterrupt(), "Input cancelled by user."),
            (EOFError(), "End of input reached."),
        ],
    )
    def test_handles_interrupted_input(self, monkeypatch, capsys, error, expected_message):
        def raise_input_error(_):
            raise error

        monkeypatch.setattr("builtins.input", raise_input_error)

        assert get_user_choice() == ""
        assert expected_message in capsys.readouterr().out
