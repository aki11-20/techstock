import pytest

from unittest.mock import patch
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime
from extensions import db
from services.search_history_service import (
    save_search_history,
    get_search_histories
)


def test_save_search_history(app):
    save_search_history(
        "flask", 7, 1, 10, 5, 200, True, None
    )

    db.session.remove()

    histories = get_search_histories()

    assert len(histories) == 1

    history = histories[0]

    assert history.query == "flask"
    assert history.top_days == 7
    assert history.page == 1
    assert history.per_page == 10
    assert history.result_count == 5
    assert history.http_status == 200
    assert history.success is True
    assert history.error_message is None
    assert history.searched_at is not None


def test_get_search_histories_order(app):
    save_search_history(
        "flask", None, 1, 10, 5, 200, True, None
    )

    first_history = get_search_histories()[0]
    first_history.searched_at = datetime(2026, 10, 21)
    db.session.commit()

    save_search_history(
        "python", None, 1, 10, 0, 429, False,
        "API回数制限"
    )

    second_history = get_search_histories()[0]
    second_history.searched_at = datetime(2026, 10, 22)
    db.session.commit()

    histories = get_search_histories()

    assert len(histories) == 2
    assert histories[0].query == "python"
    assert histories[0].success is False
    assert histories[0].http_status == 429
    assert histories[0].error_message == "API回数制限"
    assert histories[1].query == "flask"

def test_save_search_history_rollback(app):
    with patch.object(
        db.session,
        "commit",
        side_effect=SQLAlchemyError("DB commit error")
    ), patch.object(
        db.session,
        "rollback",
        wraps=db.session.rollback
    ) as mock_rollback:
        with pytest.raises(SQLAlchemyError):
            save_search_history(
                "flask", 7, 1, 10, 5, 200, True, None
            )

        mock_rollback.assert_called_once()

    assert get_search_histories() == []

    save_search_history(
        "python", None, 1, 10, 3, 200, True, None
    )

    db.session.remove()

    histories = get_search_histories()

    assert len(histories) == 1
    assert histories[0].query == "python"
    assert histories[0].result_count == 3
    assert histories[0].success is True

def test_save_search_history_without_http_status(app):
    save_search_history(
        "flask", None, 1, 10, 0, None, False,
        "通信がタイムアウトしました"
    )

    db.session.remove()

    histories = get_search_histories()

    assert len(histories) == 1

    history = histories[0]

    assert history.query == "flask"
    assert history.top_days is None
    assert history.result_count == 0
    assert history.http_status is None
    assert history.success is False
    assert history.error_message == "通信がタイムアウトしました"