import os
from base64 import b64encode
from unittest import mock

import pytest
from fastmcp import FastMCP


def test_user() -> str:
    return "username@redhat.com"


def test_password() -> str:
    return "password"


def test_token() -> str:
    username, password = test_user(), test_password()
    token = b64encode(f"{username}:{password}".encode("utf-8")).decode("utf-8")
    return token


def user_token() -> str:
    from dotenv import load_dotenv

    load_dotenv()

    username, password = os.getenv("IGLOO_USER"), os.getenv("IGLOO_PASS")
    token = b64encode(f"{username}:{password}".encode("utf-8")).decode("utf-8")
    return token


@pytest.fixture(scope="session")
def mock_auth():
    from base64 import b64decode

    from fastmcp.server.auth.providers.debug import DebugTokenVerifier

    username, password = test_user(), test_password()
    mock_verifier = DebugTokenVerifier(validate=lambda token: f"{username}:{password}" in b64decode(token).decode("utf-8"))

    with mock.patch("demo_source_mcp.auth.IglooBasicAuth", return_value=mock_verifier) as _fixture:
        yield _fixture


@pytest.fixture
def default_token() -> dict[str, str]:
    token = test_token()
    return token


@pytest.fixture
def default_headers() -> dict[str, str]:
    token = test_token()
    headers = {"Authorization": f"Bearer {token}"}
    return headers


@pytest.fixture
def user_headers() -> dict[str, str]:
    token = user_token()
    headers = {"Authorization": f"Bearer {token}"}
    return headers
