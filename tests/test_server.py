import pytest

import server
from server import calculate_readiness_score, normalize_username


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("lee215", "lee215"),
        ("  lee215  ", "lee215"),
        ("@lee215", "lee215"),
        ("https://leetcode.com/u/lee215/", "lee215"),
        ("https://leetcode.com/lee215", "lee215"),
        ("leetcode.com/u/lee215", "lee215"),
        ("https://leetcode.com/u/lee215/?tab=submissions", "lee215"),
        ("https://leetcode.com/u/lee215?utm_source=share", "lee215"),
        ("https://leetcode.com/lee215#solutions", "lee215"),
    ],
)
def test_normalize_username_accepts_names_and_profile_urls(raw, expected):
    assert normalize_username(raw) == expected


def test_readiness_score_weights_difficulty_and_active_days():
    assert calculate_readiness_score(10, 10, 10, 0) == 6.0
    assert calculate_readiness_score(0, 0, 0, 75) == 10.0
    assert calculate_readiness_score(1000, 1000, 1000, 0) == 100.0


def test_analyze_rejects_a_blank_username():
    response = server.app.test_client().get("/api/analyze", query_string={"username": "   "})
    assert response.status_code == 400


def test_analyze_looks_up_the_username_from_a_profile_url(monkeypatch):
    sent = []

    class UserNotFound:
        def raise_for_status(self):
            pass

        def json(self):
            return {"data": {"matchedUser": None}}

    def fake_post(url, json, headers, timeout):
        sent.append(json["variables"]["username"])
        return UserNotFound()

    monkeypatch.setattr(server.requests, "post", fake_post)
    response = server.app.test_client().get(
        "/api/analyze",
        query_string={"username": "https://leetcode.com/u/lee215/?tab=submissions"},
    )

    assert sent == ["lee215"]
    assert response.status_code == 404
