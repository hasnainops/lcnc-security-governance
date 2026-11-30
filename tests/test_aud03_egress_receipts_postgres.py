
from datetime import datetime, timezone

import psycopg
import pytest
from fastapi import HTTPException

from app import integration

from test_lo1_classification_postgres import (
    database_connection,
    insert_receipt_fixture,
)

from lo1_classification_support import ROOT


@pytest.fixture(scope="module")
def corrected_database(database_connection):

    with database_connection() as connection:

        connection.autocommit = True

        for name in (
            "021_controlled_egress_enforcement_receipts.sql",
            "023_complete_egress_receipts.sql",
        ):
            connection.execute(
                (ROOT / "database/migrations" / name).read_text()
            )

    with database_connection() as connection:

        _, event = insert_receipt_fixture(
            connection,
            "blocked_before_send",
            False,
            datetime.now(timezone.utc),
            None,
        )

        before = connection.execute(
            "SELECT * FROM integration_transfer_events WHERE id=%s",
            (event,),
        ).fetchone()

    with database_connection() as connection:

        connection.autocommit = True

        migration = (
            ROOT / "database/migrations/"
            "029_egress_final_destination_receipt.sql"
        ).read_text()

        connection.execute(migration)
        connection.execute(migration)

    with database_connection() as connection:

        after = connection.execute(
            "SELECT * FROM integration_transfer_events WHERE id=%s",
            (event,),
        ).fetchone()

        assert after == before

    return database_connection


@pytest.mark.parametrize(
    "outcome,allowed,has_time,status,accepted",
    [
        ("rejected_after_allow", True, True, None, True),
        ("rejected_after_allow", False, True, None, False),
        ("rejected_after_allow", True, False, None, False),
        ("rejected_after_allow", True, True, 200, False),
        ("blocked_before_send", False, True, None, True),
        ("blocked_before_send", True, True, None, False),
        ("forwarded_upstream", True, True, 202, True),
        ("forwarded_upstream", True, True, None, False),
        ("delivery_unconfirmed", True, True, None, True),
        ("delivery_unconfirmed", False, True, None, False),
        (None, True, False, None, True),
        (None, True, True, None, False),
        ("unsupported_outcome", True, True, None, False),
    ],
)
def test_corrected_receipt_constraint(
    corrected_database,
    outcome,
    allowed,
    has_time,
    status,
    accepted,
):

    timestamp = (
        datetime.now(timezone.utc)
        if has_time else None
    )

    def persist():

        with corrected_database() as connection:

            return insert_receipt_fixture(
                connection,
                outcome,
                allowed,
                timestamp,
                status,
            )

    if accepted:
        persist()
    else:
        with pytest.raises(psycopg.errors.CheckViolation):
            persist()


def test_final_rejection_persists_original_allow(
    corrected_database, monkeypatch
):

    with corrected_database() as connection:

        app_id, event_id = insert_receipt_fixture(
            connection, None, True, None, None
        )

    monkeypatch.setattr(
        integration,
        "get_connection",
        corrected_database,
    )

    monkeypatch.setattr(
        integration,
        "evaluate_and_persist",
        lambda *_args: {
            "event_id": event_id,
            "allowed": True,
            "decision": "allow",
        },
    )

    def reject_destination(**_kwargs):
        raise HTTPException(
            status_code=403,
            detail="Synthetic final destination rejection",
        )

    monkeypatch.setattr(
        integration,
        "_send_pinned_request",
        reject_destination,
    )

    payload = integration.ControlledEgressRequest(
        destination_url="https://example.invalid/receive",
        content="synthetic test",
    )

    with pytest.raises(HTTPException) as exc:

        integration.execute_controlled_egress(
            app_id, payload
        )

    assert exc.value.status_code == 403

    with corrected_database() as connection:

        result = connection.execute(
            """
            SELECT allowed, decision, enforcement_outcome,
                   enforced_at, upstream_status_code
            FROM integration_transfer_events
            WHERE id=%s
            """,
            (event_id,),
        ).fetchone()

        assert result["allowed"] is True
        assert result["decision"] == "allow"
        assert result["enforcement_outcome"] == "rejected_after_allow"
        assert result["enforced_at"] is not None
        assert result["upstream_status_code"] is None
