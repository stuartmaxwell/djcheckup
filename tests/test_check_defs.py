"""Tests the check definitions."""

from urllib.parse import urlsplit, urlunsplit

import pytest
from requests.models import PreparedRequest, Response

from djcheckup.check_defs import all_checks, hsts_header_check, https_check, xframe_header_check
from djcheckup.checks import CheckResult, SiteChecker, create_context
from tests.http import create_mock_client, create_response

url = "https://example.com"


def mock_perfect_site(request: PreparedRequest) -> Response:
    """Return a mock response that mimics a perfect Django site."""
    request_url = urlsplit(request.url)
    if request_url.path in ["/admin/", "/a/b/c/d/e/f/g/h/i/j/xyz/", "/accounts/login/"]:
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
        ("X-Frame-Options", "DENY"),
        ("Strict-Transport-Security", "max-age=31536000; includeSubDomains"),
        ("Set-Cookie", "csrftoken=xxx; Path=/; HttpOnly; Secure; SameSite=Lax"),
        ("Set-Cookie", "sessionid=xxx; Path=/; HttpOnly; Secure; SameSite=Lax"),
    ]

    return create_response(
        request,
        status_code=200,
        headers=headers,
        content="Test response content.",
    )


@pytest.fixture
def mock_client():
    """Return a mock Requests client that returns a successful response with all cookies and headers."""
    return create_mock_client(mock_perfect_site)


def test_all_checks(mock_client):
    """Test that all checks pass on a perfect site."""
    checker = SiteChecker(url=url, client=mock_client)
    results = checker.run_checks(all_checks)

    for check_result in results.check_results:
        assert check_result.result.value == CheckResult.SUCCESS.value, (
            f"Check {check_result.name} failed: {check_result.message}"
        )


def test_debug_checks_share_cached_404_response():
    """Test that not_found_check and debug_check only request the 404 probe path once."""
    requested_paths = []

    def tracking_perfect_site(request: PreparedRequest) -> Response:
        assert isinstance(request.url, str)
        requested_paths.append(urlsplit(request.url).path)
        return mock_perfect_site(request)

    client = create_mock_client(tracking_perfect_site)
    checker = SiteChecker(url=url, client=client)
    results = checker.run_checks(all_checks)

    assert all(check.result == CheckResult.SUCCESS for check in results.check_results)
    assert requested_paths.count("/a/b/c/d/e/f/g/h/i/j/xyz/") == 1


@pytest.mark.parametrize(
    ("header_value", "expected"),
    [
        ("max-age=1", True),
        ("max-age=31536000", True),
        ('includeSubDomains; MAX-AGE="3600"; preload', True),
        ("max-age=0", False),
        ("max-age=0; includeSubDomains", False),
        ('max-age="0"', False),
        ("includeSubDomains", False),
    ],
)
def test_hsts_header_check_values(header_value, expected):
    """Test that hsts_header_check accepts positive max-age values and rejects zero or missing max-age."""

    def handler(request: PreparedRequest) -> Response:
        return create_response(
            request,
            status_code=200,
            headers={"Strict-Transport-Security": header_value},
        )

    client = create_mock_client(handler)
    response = client.get(url)
    context = create_context(url=url, client=client, response=response)

    assert hsts_header_check.check(context) is expected


def test_hsts_header_check_skipped_when_https_fails():
    """Test that hsts_header_check is skipped if https_check fails."""

    def http_only_handler(request: PreparedRequest) -> Response:
        assert isinstance(request.url, str)
        if urlsplit(request.url).scheme == "https":
            return create_response(request, status_code=500)
        return create_response(
            request,
            status_code=200,
            headers={"Strict-Transport-Security": "max-age=31536000"},
        )

    client = create_mock_client(http_only_handler)
    checker = SiteChecker(url="http://example.com", client=client)
    results = checker.run_checks([https_check, hsts_header_check])

    by_id = {result.check_id: result for result in results.check_results}
    assert by_id["https_check"].result == CheckResult.FAILURE
    assert by_id["hsts_header_check"].result == CheckResult.SKIPPED


@pytest.mark.parametrize(
    ("headers", "expected"),
    [
        ({"X-Frame-Options": "DENY"}, True),
        ({"X-Frame-Options": "SAMEORIGIN"}, True),
        ({"X-Frame-Options": "sameorigin"}, True),
        ({"X-Frame-Options": "ALLOWALL"}, False),
        ({}, False),
    ],
)
def test_xframe_header_check_values(headers, expected):
    """Test that xframe_header_check accepts DENY or SAMEORIGIN and rejects invalid or missing values."""

    def handler(request: PreparedRequest) -> Response:
        return create_response(request, status_code=200, headers=headers)

    client = create_mock_client(handler)
    response = client.get(url)
    context = create_context(url=url, client=client, response=response)

    assert xframe_header_check.check(context) is expected


def test_path_checks_skipped_on_soft_404():
    """Test that admin_check, login_check, and debug_check are skipped when not_found_check fails."""

    def soft_404_handler(request: PreparedRequest) -> Response:
        return create_response(request, status_code=200, content="Soft 404 page")

    client = create_mock_client(soft_404_handler)
    checker = SiteChecker(url=url, client=client)
    results = checker.run_checks(all_checks)

    by_id = {result.check_id: result for result in results.check_results}
    assert by_id["not_found_check"].result == CheckResult.FAILURE
    assert by_id["admin_check"].result == CheckResult.SKIPPED
    assert by_id["login_check"].result == CheckResult.SKIPPED
    assert by_id["debug_check"].result == CheckResult.SKIPPED


def test_missing_cookies_return_info_and_skip_attribute_checks():
    """Test that missing csrftoken/sessionid return INFO and skip their dependent attribute checks."""

    def no_cookie_handler(request: PreparedRequest) -> Response:
        return create_response(request, status_code=200, content="No cookies here")

    client = create_mock_client(no_cookie_handler)
    checker = SiteChecker(url=url, client=client)
    results = checker.run_checks(all_checks)

    by_id = {result.check_id: result for result in results.check_results}
    assert by_id["csrf_check"].result == CheckResult.INFO
    assert by_id["csrf_httponly_check"].result == CheckResult.SKIPPED
    assert by_id["csrf_samesite_check"].result == CheckResult.SKIPPED
    assert by_id["csrf_secure_check"].result == CheckResult.SKIPPED
    assert by_id["sessionid_cookie_check"].result == CheckResult.INFO
    assert by_id["sessionid_httponly_check"].result == CheckResult.SKIPPED
    assert by_id["sessionid_samesite_check"].result == CheckResult.SKIPPED
    assert by_id["sessionid_secure_check"].result == CheckResult.SKIPPED
