import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import books
from books import Book, BookCollection


@pytest.fixture
def data_file(tmp_path, monkeypatch):
    """Point the app at a temporary, initially missing data file."""
    path = tmp_path / "data.json"
    monkeypatch.setattr(books, "DATA_FILE", str(path))
    return path


@pytest.fixture
def collection(data_file):
    """Collection pre-loaded with a few books."""
    coll = BookCollection()
    coll.add_book("The Hobbit", "J.R.R. Tolkien", 1937)
    coll.add_book("Dune", "Frank Herbert", 1965)
    coll.add_book("The Silmarillion", "J.R.R. Tolkien", 1977)
    return coll


class TestLoadBooks:
    def test_missing_file_gives_empty_collection(self, data_file):
        assert BookCollection().books == []

    def test_loads_existing_books(self, data_file):
        data_file.write_text(json.dumps([
            {"title": "Dune", "author": "Frank Herbert", "year": 1965, "read": True}
        ]))

        loaded = BookCollection().books

        assert loaded == [Book("Dune", "Frank Herbert", 1965, True)]

    def test_empty_json_list(self, data_file):
        data_file.write_text("[]")

        assert BookCollection().books == []

    @pytest.mark.parametrize("content", ["", "{not json", "[1, 2"])
    def test_corrupted_file_gives_empty_collection(self, data_file, content, capsys):
        data_file.write_text(content)

        assert BookCollection().books == []
        assert "corrupted" in capsys.readouterr().out

    def test_missing_read_field_defaults_to_false(self, data_file):
        data_file.write_text(json.dumps([
            {"title": "Dune", "author": "Frank Herbert", "year": 1965}
        ]))

        assert BookCollection().books[0].read is False


class TestSaveBooks:
    def test_save_writes_json(self, collection, data_file):
        saved = json.loads(data_file.read_text())

        assert [b["title"] for b in saved] == [
            "The Hobbit", "Dune", "The Silmarillion"
        ]

    def test_data_persists_across_instances(self, collection):
        reloaded = BookCollection()

        assert reloaded.books == collection.books

    def test_save_to_unwritable_path_raises(self, tmp_path, monkeypatch):
        monkeypatch.setattr(books, "DATA_FILE", str(tmp_path / "missing_dir" / "d.json"))
        coll = BookCollection()

        with pytest.raises(OSError):
            coll.save_books()


class TestAddBook:
    def test_returns_new_book(self, data_file):
        book = BookCollection().add_book("1984", "George Orwell", 1949)

        assert book == Book("1984", "George Orwell", 1949, False)

    def test_book_is_added_to_collection(self, collection):
        collection.add_book("1984", "George Orwell", 1949)

        assert len(collection.books) == 4

    @pytest.mark.parametrize("title", ["", "   ", "\t\n", None])
    def test_empty_title_rejected(self, data_file, title):
        coll = BookCollection()

        with pytest.raises(ValueError, match="Title cannot be empty"):
            coll.add_book(title, "Author", 2000)

        assert coll.books == []

    def test_rejected_book_is_not_saved(self, data_file):
        coll = BookCollection()
        with pytest.raises(ValueError):
            coll.add_book("", "Author", 2000)

        assert BookCollection().books == []

    def test_duplicate_titles_are_allowed(self, collection):
        collection.add_book("Dune", "Someone Else", 2000)

        assert len([b for b in collection.books if b.title == "Dune"]) == 2

    def test_unicode_title(self, data_file):
        coll = BookCollection()
        coll.add_book("Les Misérables", "Victor Hugo", 1862)

        assert BookCollection().books[0].title == "Les Misérables"

    @pytest.mark.parametrize("year", [0, -500, 99999])
    def test_unusual_years_currently_accepted(self, data_file, year):
        book = BookCollection().add_book("Odd", "Author", year)

        assert book.year == year


class TestListBooks:
    def test_empty_collection(self, data_file):
        assert BookCollection().list_books() == []

    def test_returns_all_books_in_order(self, collection):
        titles = [b.title for b in collection.list_books()]

        assert titles == ["The Hobbit", "Dune", "The Silmarillion"]


class TestFindBookByTitle:
    @pytest.mark.parametrize("query", ["The Hobbit", "the hobbit", "THE HOBBIT"])
    def test_case_insensitive_match(self, collection, query):
        assert collection.find_book_by_title(query).title == "The Hobbit"

    @pytest.mark.parametrize("query", ["", "Hobbit", "The Hobbit ", "Nope"])
    def test_no_match_returns_none(self, collection, query):
        assert collection.find_book_by_title(query) is None

    def test_empty_collection(self, data_file):
        assert BookCollection().find_book_by_title("Dune") is None

    def test_returns_first_of_duplicates(self, collection):
        collection.add_book("Dune", "Someone Else", 2000)

        assert collection.find_book_by_title("dune").author == "Frank Herbert"


class TestMarkAsRead:
    def test_marks_only_matching_book(self, collection):
        assert collection.mark_as_read("dune") is True

        read_flags = {b.title: b.read for b in collection.books}
        assert read_flags == {
            "The Hobbit": False, "Dune": True, "The Silmarillion": False
        }

    def test_change_is_persisted(self, collection):
        collection.mark_as_read("Dune")

        assert BookCollection().find_book_by_title("Dune").read is True

    def test_already_read_book_stays_read(self, collection):
        collection.mark_as_read("Dune")

        assert collection.mark_as_read("Dune") is True
        assert collection.find_book_by_title("Dune").read is True

    @pytest.mark.parametrize("title", ["", "Nope"])
    def test_unknown_title_returns_false(self, collection, title):
        assert collection.mark_as_read(title) is False
        assert not any(b.read for b in collection.books)


class TestRemoveBook:
    def test_removes_matching_book(self, collection):
        assert collection.remove_book("DUNE") is True

        assert collection.find_book_by_title("Dune") is None
        assert len(collection.books) == 2

    def test_removal_is_persisted(self, collection):
        collection.remove_book("Dune")

        assert BookCollection().find_book_by_title("Dune") is None

    def test_partial_title_does_not_match(self, collection):
        assert collection.remove_book("Hobbit") is False
        assert len(collection.books) == 3

    def test_removes_only_first_of_duplicates(self, collection):
        collection.add_book("Dune", "Someone Else", 2000)

        collection.remove_book("Dune")

        remaining = [b for b in collection.books if b.title == "Dune"]
        assert [b.author for b in remaining] == ["Someone Else"]

    def test_remove_twice_second_returns_false(self, collection):
        assert collection.remove_book("Dune") is True
        assert collection.remove_book("Dune") is False

    def test_empty_collection(self, data_file):
        assert BookCollection().remove_book("Dune") is False


class TestFindByAuthor:
    def test_finds_all_books_by_author(self, collection):
        titles = [b.title for b in collection.find_by_author("J.R.R. Tolkien")]

        assert titles == ["The Hobbit", "The Silmarillion"]

    def test_case_insensitive(self, collection):
        assert len(collection.find_by_author("j.r.r. TOLKIEN")) == 2

    @pytest.mark.parametrize("query", ["", "Tolkien", "Nobody"])
    def test_no_match_returns_empty_list(self, collection, query):
        assert collection.find_by_author(query) == []

    def test_empty_collection(self, data_file):
        assert BookCollection().find_by_author("Anyone") == []


class TestIntegration:
    def test_add_mark_remove_workflow(self, data_file):
        coll = BookCollection()
        coll.add_book("Dune", "Frank Herbert", 1965)
        coll.mark_as_read("Dune")

        assert BookCollection().find_book_by_title("Dune").read is True

        coll.remove_book("Dune")

        assert BookCollection().books == []
