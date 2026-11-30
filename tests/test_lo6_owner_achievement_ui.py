"""Verify LO6.3 achievement visibility uses owner authentication."""

from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class IdCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []

    def handle_starttag(self, tag, attrs):
        self.ids.extend(
            value
            for name, value in attrs
            if name == "id"
        )


def test_achievement_elements_present_once():
    html = (
        ROOT / "governance-portal/owner-context.html"
    ).read_text()

    parser = IdCollector()
    parser.feed(html)

    for element in (
        "achievementStatus",
        "achievementScore",
        "achievementBadge",
        "achievementAward",
        "achievementTraining",
        "achievementOutstanding",
        "refreshAchievement",
    ):
        assert parser.ids.count(element) == 1


def test_private_endpoint_and_bearer_credential():
    js = (
        ROOT / "governance-portal/owner-context.js"
    ).read_text()

    assert "/training/status/detail" in js
    assert "Authorization: `Bearer ${current.token}`" in js
    assert "validateCredential(current, applicationId)" in js
    assert "encodeURIComponent(applicationId)" in js
    assert 'cache: "no-store"' in js


def test_stale_owner_results_are_discarded():
    js = (
        ROOT / "governance-portal/owner-context.js"
    ).read_text()

    assert "achievementGeneration" in js
    assert "ticket !== achievementGeneration" in js
    assert "version !== generation" in js
    assert "current !== credential" in js
    assert "clearAchievements(" in js


def test_achievements_use_safe_text_rendering():
    js = (
        ROOT / "governance-portal/owner-context.js"
    ).read_text()

    section = js.split(
        "  let achievementGeneration = 0;", 1
    )[1].split(
        "  function selectionChanged()", 1
    )[0]

    assert "textContent" in section
    assert "innerHTML" not in section
    assert "localStorage" not in section
    assert "sessionStorage" not in section
    assert "document.cookie" not in section


def test_backend_requires_owner_verification():
    source = (
        ROOT / "governance-api/app/main.py"
    ).read_text()

    start = source.index(
        '"/applications/{application_id}/training/status/detail"'
    )

    section = source[start:start + 650]

    assert "verified_training_read(" in section
    assert "get_training_status(" in section
