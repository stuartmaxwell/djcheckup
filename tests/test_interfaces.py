"""Tests for the CLI interface."""

from importlib.metadata import version
from typing import Self
from urllib.parse import urlsplit, urlunsplit

import pytest
from requests.models import PreparedRequest, Response
from typer.testing import CliRunner

import djcheckup
from djcheckup.api import run_checks
from djcheckup.checks import SiteCheckResult
from djcheckup.cli import app
from tests.http import create_mock_client, create_response

url = "https://example.com"


def mock_perfect_site(request: PreparedRequest) -> Response:
    """Return a mock response that mimics a perfect Django site."""
    request_url = urlsplit(request.url)
    if request_url.path in [
        "/admin/",
        "/a/b/c/d/e/f/g/h/i/j/xyz/",
        "/accounts/login/",
        "/.env",
        "/.git/HEAD",
    ]:
        return create_response(
            request,
            status_code=404,
            content="Page not found.",
        )

    if request_url.scheme == "http":
        return create_response(
            request,
            status_code=301,
            headers={"Location": urlunsplit(request_url._replace(scheme="https"))},
        )

    headers = [
        ("Content-Security-Policy", "default-src 'self'"),
        ("Cross-Origin-Opener-Policy", "same-origin"),
        ("Referrer-Policy", "same-origin"),
        ("Strict-Transport-Security", "max-age=31536000; includeSubDomains"),
        ("X-Content-Type-Options", "nosniff"),
        ("X-Frame-Options", "DENY"),
        ("Set-Cookie", "csrftoken=xxx; Path=/; HttpOnly; Secure; SameSite=Lax"),
        ("Set-Cookie", "sessionid=xxx; Path=/; HttpOnly; Secure; SameSite=Lax"),
    ]

    return create_response(
        request,
        status_code=200,
        headers=headers,
        content="Test response content.",
    )


def mock_response(request: PreparedRequest) -> Response:
    """Return a barebones mock response."""
    return create_response(
        request,
        status_code=200,
        content="Test response content.",
    )


@pytest.fixture
def mock_perfect_client():
    """Return a mock Requests client that returns a successful response with all cookies and headers."""
    return create_mock_client(mock_perfect_site)


@pytest.fixture
def mock_client():
    """Return a mock Requests client that returns a successful barebones response."""
    return create_mock_client(mock_response)


def test_cli(mock_perfect_client, monkeypatch):
    """Test the CLI command with mocked HTTP client."""

    # Mock the SiteChecker to use our mock client
    def mock_site_checker_init(self, url: str, **_kwargs: dict) -> None:
        self.url = url
        self.client = mock_perfect_client
        self._client_provided = True

    monkeypatch.setattr("djcheckup.checks.SiteChecker.__init__", mock_site_checker_init)

    runner = CliRunner()
    result = runner.invoke(app, [url])
    assert result.exit_code == 0
    assert "Can I connect to your site" in result.stdout
    assert "Connected to your site" in result.stdout
    assert "Skipped" not in result.stdout
    assert "Failed" not in result.stdout


def test_cli_with_failures(mock_client, monkeypatch):
    """Test the CLI command with mocked HTTP client."""

    # Mock the SiteChecker to use our mock client
    def mock_site_checker_init(self, url: str, **_kwargs: object) -> None:
        self.url = url
        self.client = mock_client
        self._client_provided = True

    monkeypatch.setattr("djcheckup.checks.SiteChecker.__init__", mock_site_checker_init)

    runner = CliRunner()
    result = runner.invoke(app, [url])
    output = result.stdout

    assert result.exit_code == 0
    assert "Can I connect to your site" in output
    assert "Connected to your site" in output
    assert "Success" in output
    assert "Skipped" in output
    assert "Failure" in output
    assert "Info" in output


def test_cli_insecure_flag(monkeypatch):
    """Test that the --insecure flag passes verify=False to the SiteChecker class."""
    captured_kwargs = {}

    """
    This `MockSiteChecker` class is a fake `SiteChecker` class that captures the kwargs passed to it.
    """

    class MockSiteChecker:
        def __init__(self, url: str, **kwargs: dict) -> None:
            captured_kwargs.update(kwargs)

        def run_checks(self, checks: list) -> SiteCheckResult:
            """Just returns an empty SiteCheckResult."""
            return SiteCheckResult(url=url, check_results=[])

        def __enter__(self) -> Self:
            return self

        def __exit__(self, *args: object) -> None:
            pass

    # Patch SiteChecker in the cli module
    monkeypatch.setattr("djcheckup.cli.SiteChecker", MockSiteChecker)

    runner = CliRunner()

    # Test with --insecure
    captured_kwargs.clear()
    result = runner.invoke(app, [url, "--insecure"])
    assert result.exit_code == 0
    assert captured_kwargs.get("verify") is False

    # Test without --insecure (default)
    captured_kwargs.clear()
    result = runner.invoke(app, [url])
    assert result.exit_code == 0
    assert captured_kwargs.get("verify") is True


def test_cli_json_output(mock_perfect_client, monkeypatch):
    """Test the CLI command with mocked HTTP client."""

    # Mock the SiteChecker to use our mock client
    def mock_site_checker_init(self, url: str, **_kwargs: object) -> None:
        self.url = url
        self.client = mock_perfect_client
        self._client_provided = True

    monkeypatch.setattr("djcheckup.checks.SiteChecker.__init__", mock_site_checker_init)

    runner = CliRunner()
    result = runner.invoke(app, [url, "--output-json"])
    assert result.exit_code == 0
    assert '"check_id": "first_check"' in result.stdout
    assert '"name": "Can I connect to your site?"' in result.stdout
    assert '"message": "Connected to your site successfully."' in result.stdout
    assert "Skipped" not in result.stdout
    assert "Failed" not in result.stdout


def test_run_checks_command(mock_perfect_client):
    """Test the run_checks command with mocked HTTP client."""
    result = run_checks(url, client=mock_perfect_client)
    assert isinstance(result, dict)
    assert "url" in result
    assert "check_results" in result
    assert result["check_results"][0]["check_id"] == "first_check"


def test_run_checks_command_json(mock_perfect_client):
    """Test the run_checks command with mocked HTTP client."""
    result = run_checks(url, output_format="json", client=mock_perfect_client)
    assert isinstance(result, str)


def test_run_checks_command_unknown_output_format():
    """Test that an invalid output_format raises ValueError before making HTTP requests."""
    called = False

    def fail_if_called(request: PreparedRequest) -> Response:
        nonlocal called
        called = True
        return create_response(request, status_code=200)

    client = create_mock_client(fail_if_called)

    with pytest.raises(ValueError):
        run_checks(url, output_format="unknown", client=client)  # type: ignore

    assert called is False


def test_package_version():
    """Test that package __version__ matches installed distribution metadata."""
    assert djcheckup.__version__ == version("djcheckup")
