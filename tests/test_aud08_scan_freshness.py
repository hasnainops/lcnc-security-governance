
from uuid import uuid4

import httpx
import pytest

from fastapi import HTTPException
from psycopg import sql
from psycopg.types.json import Jsonb

from app import security_scan
from lo1_classification_support import ROOT
from test_lo1_classification_postgres import database_connection


MIGRATION = (
    ROOT / "database/migrations/"
    "030_security_scan_revision.sql"
)


@pytest.fixture(scope="module")
def corrected_database(database_connection):

    with database_connection() as db:
        db.autocommit = True
        db.execute(MIGRATION.read_text())

    return database_connection


@pytest.fixture
def fixture(corrected_database, monkeypatch):

    connect = corrected_database
    app_id = uuid4()

    with connect() as db:
        db.execute(
            """
            INSERT INTO applications (
                id, external_id, name, platform,
                registration_status,
                owner_name, owner_email,
                data_classification,
                external_integration_count,
                unapproved_integration_count,
                connector_metadata
            )
            VALUES (
                %s,%s,'Synthetic scan fixture','appsmith',
                'registered','Test owner','owner@example.test',
                'internal',0,0,'HTTPS integration'
            )
            """,
            (app_id, "aud08-" + app_id.hex),
        )

    monkeypatch.setattr(
        security_scan, "get_connection", connect
    )

    yield connect, app_id

    with connect() as db:
        db.execute(
            "DELETE FROM applications WHERE id=%s",
            (app_id,),
        )


def scanner_response(url):

    return httpx.Response(
        200,
        request=httpx.Request("POST", url),
        json={
            "scanner_version": "synthetic-scanner-v1",
            "finding_count": 0,
            "highest_severity": None,
            "passed": True,
            "findings": [],
        },
    )


def read_state(connect, app_id):

    with connect() as db:

        app = db.execute(
            "SELECT * FROM applications WHERE id=%s",
            (app_id,),
        ).fetchone()

        history = db.execute(
            """
            SELECT * FROM security_scans
            WHERE application_id=%s
            """,
            (app_id,),
        ).fetchall()

        return app, history


def change_field(connect, app_id, field, value):

    with connect() as db:
        db.execute(
            sql.SQL(
                "UPDATE applications SET {}=%s WHERE id=%s"
            ).format(sql.Identifier(field)),
            (value, app_id),
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("registration_status", "unregistered"),
        ("owner_name", "New owner"),
        ("owner_email", "new-owner@example.test"),
        ("data_classification", "restricted"),
        ("internet_exposed", True),
        ("external_integration_count", 1),
        ("unapproved_integration_count", 1),
        ("credential_type", "api_key"),
        ("connector_metadata", "Changed integration"),
        ("workflow_security_metadata", Jsonb({"http_action_count": 1})),
    ],
)
def test_changed_inputs_reject_inflight_scan(
    fixture, monkeypatch, field, value
):

    connect, app_id = fixture

    before, _ = read_state(connect, app_id)

    def during_scan(url, **kwargs):
        change_field(connect, app_id, field, value)
        return scanner_response(url)

    monkeypatch.setattr(
        security_scan.httpx, "post", during_scan
    )

    with pytest.raises(HTTPException) as exc:
        security_scan.scan_and_persist(app_id)

    assert exc.value.status_code == 409

    app, history = read_state(connect, app_id)

    assert app["security_scan_status"] == "stale"
    assert app["security_scan_passed"] is None
    assert app["security_scan_revision"] == (
        before["security_scan_revision"] + 1
    )
    assert history == []


def test_unchanged_evidence_permits_scan(
    fixture, monkeypatch
):

    connect, app_id = fixture

    before, _ = read_state(connect, app_id)

    def during_scan(url, **kwargs):

        # An unrelated polling update must not
        # invalidate identical scanner inputs.
        with connect() as db:
            db.execute(
                """
                UPDATE applications
                SET last_seen_at=NOW()
                WHERE id=%s
                """,
                (app_id,),
            )

        return scanner_response(url)

    monkeypatch.setattr(
        security_scan.httpx, "post", during_scan
    )

    result = security_scan.scan_and_persist(app_id)

    app, history = read_state(connect, app_id)

    assert result["passed"] is True
    assert app["security_scan_status"] == "scanned"
    assert app["security_scan_revision"] == (
        before["security_scan_revision"]
    )
    assert len(history) == 1


def test_change_and_restore_still_rejects_old_scan(
    fixture, monkeypatch
):

    connect, app_id = fixture

    def during_scan(url, **kwargs):

        change_field(
            connect, app_id,
            "data_classification", "restricted"
        )

        change_field(
            connect, app_id,
            "data_classification", "internal"
        )

        return scanner_response(url)

    monkeypatch.setattr(
        security_scan.httpx, "post", during_scan
    )

    with pytest.raises(HTTPException) as exc:
        security_scan.scan_and_persist(app_id)

    assert exc.value.status_code == 409

    app, history = read_state(connect, app_id)

    assert app["security_scan_status"] == "stale"
    assert history == []


def test_post_scan_change_preserves_history(
    fixture, monkeypatch
):

    connect, app_id = fixture

    monkeypatch.setattr(
        security_scan.httpx,
        "post",
        lambda url, **kwargs: scanner_response(url),
    )

    security_scan.scan_and_persist(app_id)

    before, history = read_state(connect, app_id)

    assert before["security_scan_passed"] is True
    assert len(history) == 1

    change_field(
        connect, app_id,
        "unapproved_integration_count", 1
    )

    after, retained = read_state(connect, app_id)

    assert after["security_scan_status"] == "stale"

    for field in (
        "security_scan_passed",
        "security_finding_count",
        "security_highest_severity",
        "security_scanner_version",
        "security_scanned_at",
    ):
        assert after[field] is None

    assert retained == history


def test_newer_scan_cannot_be_overwritten(
    fixture, monkeypatch
):

    connect, app_id = fixture

    def delayed_scan(url, **kwargs):

        monkeypatch.setattr(
            security_scan.httpx,
            "post",
            lambda url, **kwargs: scanner_response(url),
        )

        # Complete a second scan before the first
        # receives its delayed response.
        security_scan.scan_and_persist(app_id)

        return scanner_response(url)

    monkeypatch.setattr(
        security_scan.httpx, "post", delayed_scan
    )

    with pytest.raises(HTTPException) as exc:
        security_scan.scan_and_persist(app_id)

    assert exc.value.status_code == 409

    app, history = read_state(connect, app_id)

    assert app["security_scan_passed"] is True
    assert len(history) == 1


def test_migration_reapplication_preserves_current_scan(
    fixture, monkeypatch
):

    connect, app_id = fixture

    monkeypatch.setattr(
        security_scan.httpx,
        "post",
        lambda url, **kwargs: scanner_response(url),
    )

    security_scan.scan_and_persist(app_id)

    before = read_state(connect, app_id)

    with connect() as db:
        db.autocommit = True
        db.execute(MIGRATION.read_text())

    assert read_state(connect, app_id) == before
