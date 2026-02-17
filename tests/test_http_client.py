import time

import requests

from app.http_client import Client
from app.tokens import OAuth2Token, token_from_iso


def test_client_uses_requests_session():
    c = Client()
    assert isinstance(c.session, requests.Session)


def test_token_from_iso_uses_dateutil():
    t = token_from_iso("ok", "2099-01-01T00:00:00Z")
    assert isinstance(t, OAuth2Token)
    assert t.access_token == "ok"
    assert not t.expired


def test_api_request_sets_auth_header_when_token_is_valid():
    c = Client()
    c.oauth2_token = OAuth2Token(access_token="ok", expires_at=int(time.time()) + 3600)

    resp = c.request("GET", "/me", api=True)

    assert resp["headers"].get("Authorization") == "Bearer ok"


def test_api_request_refreshes_when_token_is_missing():
    c = Client()
    c.oauth2_token = None

    resp = c.request("GET", "/me", api=True)

    assert resp["headers"].get("Authorization") == "Bearer fresh-token"


def test_api_request_refreshes_when_token_is_dict():
    c = Client()
    c.oauth2_token = {"access_token": "stale", "expires_at": 0}

    resp = c.request("GET", "/me", api=True)

    assert resp["headers"].get("Authorization") == "Bearer fresh-token"


def test_dict_token_is_replaced_with_oauth2token_after_refresh():
    """Bug reproducer: dict token must be replaced by a real OAuth2Token."""
    c = Client()
    c.oauth2_token = {"access_token": "stale", "expires_at": 0}

    c.request("GET", "/me", api=True)

    assert isinstance(c.oauth2_token, OAuth2Token)
    assert c.oauth2_token.access_token == "fresh-token"


def test_non_empty_dict_token_triggers_refresh():
    """Bug reproducer: even a dict with valid-looking keys should refresh."""
    c = Client()
    c.oauth2_token = {"access_token": "old", "expires_at": 9999999999}

    resp = c.request("GET", "/data", api=True)

    assert resp["headers"].get("Authorization") == "Bearer fresh-token"
    assert isinstance(c.oauth2_token, OAuth2Token)