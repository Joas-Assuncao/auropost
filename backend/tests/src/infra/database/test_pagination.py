from __future__ import annotations

import uuid
from datetime import UTC, datetime
from unittest.mock import MagicMock

import pytest

from src.infra.database.pagination import (
    CursorParams,
    apply_cursor_to_query,
    decode_cursor,
    encode_cursor,
)

_DT = datetime(2026, 7, 12, 10, 0, 0, tzinfo=UTC)
_ID = uuid.UUID("11111111-1111-1111-1111-111111111111")


class TestEncodeDecode:
    def test_roundtrip(self):
        cursor = encode_cursor(_DT, _ID)
        dt, uid = decode_cursor(cursor)
        assert dt == _DT
        assert uid == _ID

    def test_different_datetimes_produce_different_cursors(self):
        dt2 = datetime(2026, 1, 1, tzinfo=UTC)
        assert encode_cursor(_DT, _ID) != encode_cursor(dt2, _ID)

    def test_decode_invalid_raises_value_error(self):
        with pytest.raises(ValueError, match="invalid cursor"):
            decode_cursor("not-a-valid-cursor")

    def test_decode_garbage_base64_raises_value_error(self):
        with pytest.raises(ValueError, match="invalid cursor"):
            decode_cursor("dGhpcyBpcyBub3QgYSBjdXJzb3I=")


class TestCursorParams:
    def test_default_limit(self):
        p = CursorParams()
        assert p.limit == 50

    def test_limit_clamped_to_max(self):
        p = CursorParams(limit=999)
        assert p.limit == 100

    def test_limit_clamped_to_min(self):
        p = CursorParams(limit=0)
        assert p.limit == 1

    def test_custom_limit_within_range(self):
        p = CursorParams(limit=25)
        assert p.limit == 25

    def test_cursor_defaults_none(self):
        p = CursorParams()
        assert p.cursor is None


def _make_row(created_at: datetime, record_id: uuid.UUID):
    row = MagicMock()
    row.created_at = created_at
    row.id = record_id
    return row


class TestApplyCursorToQuery:
    def _make_query(self, rows: list):
        q = MagicMock()
        q.filter.return_value = q
        q.limit.return_value = q
        q.all.return_value = rows
        return q

    def _make_model(self):
        m = MagicMock()
        m.created_at = MagicMock()
        m.id = MagicMock()
        return m

    def test_first_page_no_cursor(self):
        ids = [uuid.uuid4() for _ in range(3)]
        dts = [datetime(2026, 7, i + 1, tzinfo=UTC) for i in range(3)]
        rows = [_make_row(dts[i], ids[i]) for i in range(3)]
        query = self._make_query(rows)
        model = self._make_model()

        params = CursorParams(limit=3)
        items, next_cursor, has_more = apply_cursor_to_query(query, model, params)

        assert len(items) == 3
        assert has_more is False
        assert next_cursor is None
        query.filter.assert_not_called()

    def test_has_more_returns_next_cursor(self):
        ids = [uuid.uuid4() for _ in range(4)]
        dts = [datetime(2026, 7, i + 1, tzinfo=UTC) for i in range(4)]
        rows = [_make_row(dts[i], ids[i]) for i in range(4)]
        query = self._make_query(rows)
        model = self._make_model()

        params = CursorParams(limit=3)
        items, next_cursor, has_more = apply_cursor_to_query(query, model, params)

        assert len(items) == 3
        assert has_more is True
        assert next_cursor is not None
        decoded_dt, decoded_id = decode_cursor(next_cursor)
        assert decoded_dt == dts[2]
        assert decoded_id == ids[2]

    def test_cursor_param_adds_filter(self):
        rows = []
        query = self._make_query(rows)
        model = self._make_model()

        col = MagicMock()
        col.__lt__ = MagicMock(return_value=MagicMock())
        col.__eq__ = MagicMock(return_value=MagicMock())
        model.created_at = col
        model.id = col

        cursor = encode_cursor(_DT, _ID)
        params = CursorParams(limit=10, cursor=cursor)
        apply_cursor_to_query(query, model, params)

        query.filter.assert_called_once()

    def test_empty_result_no_cursor(self):
        query = self._make_query([])
        model = self._make_model()

        params = CursorParams(limit=10)
        items, next_cursor, has_more = apply_cursor_to_query(query, model, params)

        assert items == []
        assert has_more is False
        assert next_cursor is None
