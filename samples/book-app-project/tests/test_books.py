import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import importlib
import pytest
import books
from books import BookCollection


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


def test_list_unread_books_returns_only_unread_books():
    collection = BookCollection()
    collection.add_book("1984", "George Orwell", 1949)
    collection.add_book("Dune", "Frank Herbert", 1965)
    collection.mark_as_read("Dune")

    unread_books = collection.list_unread_books()

    assert [book.title for book in unread_books] == ["1984"]


def test_list_unread_books_returns_empty_when_all_books_are_read():
    collection = BookCollection()
    collection.add_book("1984", "George Orwell", 1949)
    collection.mark_as_read("1984")

    unread_books = collection.list_unread_books()

    assert unread_books == []


def test_list_unread_books_returns_empty_when_collection_is_empty():
    collection = BookCollection()

    unread_books = collection.list_unread_books()

    assert unread_books == []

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


def test_handle_unread_prints_only_unread_books(monkeypatch, capsys):
    book_app = importlib.reload(importlib.import_module("book_app"))
    collection = BookCollection()
    collection.add_book("1984", "George Orwell", 1949)
    collection.add_book("Dune", "Frank Herbert", 1965)
    collection.mark_as_read("Dune")
    monkeypatch.setattr(book_app, "collection", collection)

    book_app.handle_unread()

    output = capsys.readouterr().out
    assert "1984 by George Orwell (1949)" in output
    assert "Dune by Frank Herbert (1965)" not in output


def test_handle_unread_prints_empty_message_when_no_unread_books(monkeypatch, capsys):
    book_app = importlib.reload(importlib.import_module("book_app"))
    collection = BookCollection()
    collection.add_book("1984", "George Orwell", 1949)
    collection.mark_as_read("1984")
    monkeypatch.setattr(book_app, "collection", collection)

    book_app.handle_unread()

    output = capsys.readouterr().out
    assert "No books found." in output


def test_unread_command_is_registered():
    book_app = importlib.reload(importlib.import_module("book_app"))

    assert "unread" in book_app.COMMAND_HANDLERS


def test_show_help_includes_unread_command(capsys):
    book_app = importlib.reload(importlib.import_module("book_app"))

    book_app.show_help()

    output = capsys.readouterr().out
    assert "unread   - Show unread books" in output
