"""Database migrations: new databases, databases from older versions, and model drift."""

from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import create_engine, inspect, text

from app.db import BASELINE_REVISION, Base, migrate_database


def _url(tmp_path) -> str:
    return f"sqlite:///{tmp_path / 'fovea.db'}"


def _version(url: str) -> str:
    with create_engine(url).connect() as conn:
        return conn.execute(text("select version_num from alembic_version")).scalar_one()


def test_a_new_database_gets_every_table_and_matches_the_models(tmp_path):
    url = _url(tmp_path)

    migrate_database(url)

    engine = create_engine(url)
    tables = set(inspect(engine).get_table_names())
    assert {"users", "documents", "progress", "reading_sessions"} <= tables
    with engine.connect() as conn:
        drift = compare_metadata(MigrationContext.configure(conn), Base.metadata)
    assert drift == []


def test_a_database_from_an_older_version_keeps_its_data_and_is_brought_up_to_date(tmp_path):
    url = _url(tmp_path)
    # What older versions left behind: the baseline tables, no migration history.
    migrate_database(url, target=BASELINE_REVISION)
    engine = create_engine(url)
    with engine.begin() as conn:
        conn.execute(text("drop table alembic_version"))
        conn.execute(
            text(
                "insert into users (email, hashed_password, preferred_wpm, created_at)"
                " values ('old@example.com', 'x', 300, '2026-01-01')"
            )
        )

    migrate_database(url)

    with engine.connect() as conn:
        assert conn.execute(text("select preferred_wpm from users")).scalar_one() == 300
    # There is no sign-in, so nothing about it is kept.
    assert {"email", "hashed_password"}.isdisjoint(
        c["name"] for c in inspect(engine).get_columns("users")
    )
    indexes = {i["name"] for i in inspect(engine).get_indexes("reading_sessions")}
    assert "ix_reading_sessions_user_created" in indexes
    assert _version(url) != BASELINE_REVISION


def test_running_migrations_twice_changes_nothing(tmp_path):
    url = _url(tmp_path)
    migrate_database(url)
    first = _version(url)

    migrate_database(url)

    assert _version(url) == first


def test_separate_accounts_become_one_library(tmp_path):
    url = _url(tmp_path)
    migrate_database(url, target="0002")
    engine = create_engine(url)
    with engine.begin() as conn:
        for n in (1, 2):
            conn.execute(
                text(
                    "insert into users (id, email, hashed_password, preferred_wpm, created_at)"
                    " values (:n, :n || '@example.com', 'x', 300, '2026-01-01')"
                ),
                {"n": n},
            )
            conn.execute(
                text(
                    "insert into documents (id, user_id, title, original_filename, stored_path,"
                    " tokens_path, page_count, word_count, status, created_at)"
                    " values (:n, :n, 'a', 'a.pdf', 'a', 'a', 1, 100, 'ready', '2026-01-01')"
                ),
                {"n": n},
            )
            conn.execute(
                text(
                    "insert into progress (user_id, document_id, word_index, page, wpm, updated_at)"
                    " values (:n, :n, :n, 1, 300, '2026-01-01')"
                ),
                {"n": n},
            )

    migrate_database(url)

    with engine.connect() as conn:
        assert conn.execute(text("select id from users")).scalars().all() == [1]
        owners = conn.execute(text("select id, user_id from documents order by id")).all()
        places = conn.execute(
            text("select document_id, user_id, word_index from progress order by document_id")
        ).all()
    assert [tuple(r) for r in owners] == [(1, 1), (2, 1)]
    assert [tuple(r) for r in places] == [(1, 1, 1), (2, 1, 2)]
