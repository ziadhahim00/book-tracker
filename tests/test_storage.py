import json
import os
from pathlib import Path

import pytest

from services.Book_manager import BookManager, StorageError


def load(path):
    manager = BookManager(str(path))
    manager.load_books()
    return manager


def damaged_copies(folder):
    return sorted(folder.glob("*.damaged-*"))


def test_missing_file_and_folder_start_an_empty_library(tmp_path, make_book):
    path = tmp_path / "new" / "books.json"
    manager = load(path)

    assert (manager.books, manager.warnings) == ({}, [])
    assert manager.add_book(make_book())[0] is True
    assert list(load(path).books) == ["1"]


@pytest.mark.parametrize("content", [
    b"", b"{bad", b"[]", b"{}", b'{"books": []}', b'{"books": {"\xff\xfe"', b'{"books": {"a": {"id": "a"',
])
def test_damaged_file_is_kept_and_the_library_still_opens(tmp_path, make_book, content):
    path = tmp_path / "books.json"
    path.write_bytes(content)

    manager = load(path)

    assert manager.books == {}
    assert len(manager.warnings) == 1
    assert manager.add_book(make_book())[0] is True
    assert [copy.read_bytes() for copy in damaged_copies(tmp_path)] == [content]


def test_damaged_file_is_restored_from_the_backup(manager, tmp_path):
    # The backup holds the library as it was before the last change.
    Path(manager.file_path).write_text("{bad")

    restored = load(manager.file_path)

    assert list(restored.books) == ["a", "b"]
    assert any("restored" in warning for warning in restored.warnings)
    assert damaged_copies(tmp_path)[0].read_text() == "{bad"
    assert load(manager.file_path).warnings == []


def test_deleted_file_is_restored_from_the_backup(manager):
    os.remove(manager.file_path)

    assert list(load(manager.file_path).books) == ["a", "b"]


def test_both_files_damaged_are_both_kept(manager, tmp_path):
    Path(manager.file_path).write_text("{bad 1")
    Path(manager.backup_path).write_text("{bad 2")

    assert load(manager.file_path).books == {}
    assert {copy.read_text() for copy in damaged_copies(tmp_path)} == {"{bad 1", "{bad 2"}


def test_one_bad_record_does_not_hide_or_lose_the_others(tmp_path, make_book):
    path = tmp_path / "books.json"
    good = make_book("good").to_dict()
    bad = {"id": "bad", "rating": "five", "extra": [1, 2]}
    wrong_key = make_book("other").to_dict()
    path.write_text(json.dumps({"books": {"good": good, "bad": bad, "key": wrong_key}}))

    manager = load(path)

    assert list(manager.books) == ["good"]
    assert len(manager.warnings) == 2
    assert manager.add_book(make_book("bad"))[0] is False
    assert manager.update_book("good", {"notes": "x"})[0] is True
    saved = json.loads(path.read_text())["books"]
    assert (saved["bad"], saved["key"]) == (bad, wrong_key)


def test_file_saved_by_notepad_with_a_bom_opens(tmp_path, make_book):
    path = tmp_path / "books.json"
    data = {"books": {"1": make_book(title="كتاب").to_dict()}}
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8-sig")

    assert load(path).books["1"].title == "كتاب"


@pytest.mark.parametrize("action", [
    lambda manager, book: manager.add_book(book),
    lambda manager, book: manager.update_book("a", {"rating": 1}),
    lambda manager, book: manager.delete_book("a"),
])
def test_failed_save_changes_nothing(manager, make_book, monkeypatch, tmp_path, action):
    before_file = Path(manager.file_path).read_bytes()
    before_books = {id: book.to_dict() for id, book in manager.books.items()}

    def disk_full(*args):
        raise OSError("No space left on device")

    monkeypatch.setattr("services.Book_manager.os.replace", disk_full)
    success, message = action(manager, make_book("new"))

    assert success is False
    assert "No space left" in message
    assert Path(manager.file_path).read_bytes() == before_file
    assert {id: book.to_dict() for id, book in manager.books.items()} == before_books
    assert list(tmp_path.glob("*.tmp")) == []


def test_unwritable_value_leaves_the_file_intact(manager):
    before = Path(manager.file_path).read_bytes()
    manager.books["a"].notes = object()

    with pytest.raises(StorageError):
        manager.save_books()
    assert Path(manager.file_path).read_bytes() == before


def test_unreadable_file_is_reported_and_not_replaced(tmp_path):
    path = tmp_path / "books.json"
    path.mkdir()

    with pytest.raises(StorageError):
        load(path)
    assert path.is_dir()
