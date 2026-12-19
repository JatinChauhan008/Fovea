"""Database helpers and the ownership check, against the real test database."""

import pytest
from fastapi import HTTPException

from app.db import SessionLocal
from app.models import Progress, ReadingSession, User
from app.permissions import get_owned_document
from app.queries.documents import create_document, delete_document, list_documents
from app.queries.progress import find_progress, progress_by_document, save_progress
from app.queries.sessions import add_reading_session
from app.queries.users import ensure_reader, get_reader


@pytest.fixture
def db():
    with SessionLocal() as session:
        yield session


def _reader(db) -> User:
    user = User()
    db.add(user)
    db.commit()
    return user


def _document(db, user: User, title: str = "Book"):
    return create_document(
        db,
        user_id=user.id,
        title=title,
        original_filename=f"{title}.pdf",
        stored_path="nowhere.pdf",
        tokens_path="nowhere.json",
        page_count=10,
        word_count=1000,
    )


def test_there_is_one_reader_however_often_it_is_set_up(db):
    reader = ensure_reader(db)

    assert ensure_reader(db).id == reader.id
    assert get_reader(db).id == reader.id


def test_list_documents_returns_only_the_readers_own_newest_first(db):
    reader, other = _reader(db), _reader(db)
    first = _document(db, reader, "First")
    second = _document(db, reader, "Second")
    _document(db, other, "Not yours")

    assert [d.id for d in list_documents(db, reader.id)] == [second.id, first.id]


def test_deleting_a_document_removes_its_place_and_reading_history(db):
    reader = _reader(db)
    document = _document(db, reader)
    save_progress(db, reader, document.id, word_index=5, page=1, wpm=300)
    add_reading_session(
        db,
        user_id=reader.id,
        document_id=document.id,
        start_index=0,
        end_index=5,
        words_read=5,
        wpm=300,
        duration_seconds=1.0,
    )

    delete_document(db, document)

    assert db.query(Progress).filter_by(document_id=document.id).count() == 0
    assert db.query(ReadingSession).filter_by(document_id=document.id).count() == 0


def test_save_progress_creates_then_updates_one_place_and_remembers_the_speed(db):
    reader = _reader(db)
    document = _document(db, reader)

    save_progress(db, reader, document.id, word_index=10, page=1, wpm=300)
    save_progress(db, reader, document.id, word_index=40, page=2, wpm=450)

    place = find_progress(db, reader.id, document.id)
    assert (place.word_index, place.page, place.wpm) == (40, 2, 450)
    assert list(progress_by_document(db, reader.id)) == [document.id]
    db.refresh(reader)
    assert reader.preferred_wpm == 450


def test_two_first_saves_at_once_keep_one_place(db, monkeypatch):
    reader = _reader(db)
    document = _document(db, reader)
    save_progress(db, reader, document.id, word_index=10, page=1, wpm=300)

    # The second save looked before the first had been written, so it saw no place.
    answers = iter([None])
    monkeypatch.setattr(
        "app.queries.progress.find_progress", lambda *args: next(answers, find_progress(*args))
    )
    save_progress(db, reader, document.id, word_index=40, page=2, wpm=300)

    assert find_progress(db, reader.id, document.id).word_index == 40


def test_the_owner_can_load_their_document(db):
    reader = _reader(db)
    document = _document(db, reader)

    assert get_owned_document(db, document.id, reader).id == document.id


def test_someone_elses_document_looks_exactly_like_a_missing_one(db):
    owner, stranger = _reader(db), _reader(db)
    document = _document(db, owner)

    with pytest.raises(HTTPException) as theirs:
        get_owned_document(db, document.id, stranger)
    with pytest.raises(HTTPException) as missing:
        get_owned_document(db, 10**9, stranger)

    assert theirs.value.status_code == missing.value.status_code == 404
    assert theirs.value.detail == missing.value.detail
