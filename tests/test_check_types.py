"""Test the different types of checks."""

from urllib.parse import urlsplit, urlunsplit

import pytest
from requests.models import PreparedRequest, Response

from djcheckup.checks import (
    CheckResponse,
    CheckResult,
    ContentCheck,
    CookieCheck,
    CookieHttpOnlyCheck,
    CookieSameSiteCheck,
    CookieSecureCheck,
    HeaderCheck,
    PathCheck,
    SchemeCheck,
    SeverityWeight,
    create_context,
)
from tests.http import create_mock_client, create_response

url = "https://example.com"


def mock_response(request: PreparedRequest) -> Response:
    """Return a fake response for any request."""
    headers = [
        ("test-header-name", "test-header-value"),
        ("Set-Cookie", "test-simple-cookie1=test-val1; Path=/"),
        ("Set-Cookie", "test-complex-cookie2=test-val2; Path=/; HttpOnly; Secure; SameSite=Strict"),
    ]
    return create_response(
        request,
        status_code=200,
        headers=headers,
        content="Test response content.",
    )


def mock_response_404(request: PreparedRequest) -> Response:
    """Return a fake response for any request."""
    return create_response(
        request,
        status_code=404,
        content="Page not found.",
    )


def mock_response_redirect_to_https(request: PreparedRequest) -> Response:
    """Return a fake response for any request."""
    request_url = urlsplit(request.url)
    if request_url.scheme == "http":
        return create_response(
            request,
            status_code=301,
            headers={"Location": urlunsplit(request_url._replace(scheme="https"))},
        )
    return create_response(
        request,
        status_code=200,
        content="Test response content.",
    )


def mock_empty_response(request: PreparedRequest) -> Response:
    """Return a fake response with no content."""
    return create_response(
        request,
        status_code=200,
        content="",
    )


@pytest.fixture
def mock_client():
    """Return a mock HTTP client."""
    return create_mock_client(mock_response)


@pytest.fixture
def mock_client_404():
    """Return a mock HTTP client."""
    return create_mock_client(mock_response_404)


@pytest.fixture
def mock_client_redirect():
    """Return a mock HTTP client."""
    return create_mock_client(mock_response_redirect_to_https)


@pytest.fixture
def mock_client_empty():
    """Return a mock HTTP client."""
    return create_mock_client(mock_empty_response)


@pytest.fixture
def context(mock_client):
    """Create a SiteCheckContext context object."""
    response = mock_client.get(url)
    return create_context(url=url, client=mock_client, response=response)


@pytest.fixture
def context_404(mock_client_404):
    """Create a SiteCheckContext context object."""
    response = mock_client_404.get(url)
    return create_context(url=url, client=mock_client_404, response=response)


@pytest.fixture
def context_redirect(mock_client_redirect):
    """Create a SiteCheckContext context object."""
    response = mock_client_redirect.get(url)
    return create_context(url=url, client=mock_client_redirect, response=response)


@pytest.fixture
def context_empty(mock_client_empty):
    """Create a SiteCheckContext context object."""
    response = mock_client_empty.get(url)
    return create_context(url=url, client=mock_client_empty, response=response)


def test_content_check(context):
    """Test the content check where the content exists."""
    content_check = ContentCheck(
        check_id="content_check",
        name="Test Content Check",
        content="Test response content",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert content_check.check(context) is True


def test_content_check_empty(context_empty):
    """Test the content check where the content is empty."""
    content_check = ContentCheck(
        check_id="content_check",
        name="Test Content Check",
        content="Test response content",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert content_check.check(context_empty) is False


def test_content_check_fail(context):
    """Test the content check where the content does not exist."""
    content_check_fail = ContentCheck(
        check_id="content_check_fail",
        name="Test Content Check",
        content="missing content",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert content_check_fail.check(context) is False


def test_content_check_path(context):
    """Test the content check where the content exists."""
    content_check_path = ContentCheck(
        check_id="content_check_path",
        name="Test Content Check",
        content="Test response content",
        path="/test",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert content_check_path.check(context) is True


def test_content_check_path_fail(context):
    """Test the content check where the content exists."""
    content_check_path_fail = ContentCheck(
        check_id="content_check_path_fail",
        name="Test Content Check",
        content="missing content",
        path="/test",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert content_check_path_fail.check(context) is False


def test_content_check_pattern(context):
    """Test the content check with a regex pattern matching case-sensitively."""
    content_check = ContentCheck(
        check_id="content_check_pattern",
        name="Test Content Pattern Check",
        pattern=r"Test response \w+\.",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="Test failure message",
    )

    assert content_check.check(context) is True


def test_content_check_pattern_fail(context):
    """Test that ContentCheck pattern matching is case-sensitive and returns False on mismatch."""
    content_check = ContentCheck(
        check_id="content_check_pattern_fail",
        name="Test Content Pattern Check",
        pattern=r"TEST RESPONSE",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="Test failure message",
    )

    assert content_check.check(context) is False


def test_content_check_validation():
    """Test that ContentCheck requires exactly one of content or pattern."""
    with pytest.raises(ValueError):
        ContentCheck(
            check_id="content_check_neither",
            name="Test Neither",
            success=True,
            severity=SeverityWeight.MEDIUM,
            success_message="ok",
            failure_message="fail",
        )

    with pytest.raises(ValueError):
        ContentCheck(
            check_id="content_check_both",
            name="Test Both",
            content="abc",
            pattern=r"abc",
            success=True,
            severity=SeverityWeight.MEDIUM,
            success_message="ok",
            failure_message="fail",
        )


def test_cookie_check(context):
    """Test the cookie check where the cookie exists."""
    cookie_check = CookieCheck(
        check_id="cookie_check",
        name="Test Cookie Check",
        cookie_name="test-simple-cookie1",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_check.check(context) is True


def test_cookie_check_empty(context_empty):
    """Test the cookie check where there are no cookies."""
    cookie_check = CookieCheck(
        check_id="cookie_check",
        name="Test Cookie Check",
        cookie_name="test-simple-cookie1",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_check.check(context_empty) is False


def test_cookie_check_fail(context):
    """Test the cookie check where the cookie does not exist."""
    cookie_check_fail = CookieCheck(
        check_id="cookie_check_fail",
        name="Test Cookie Check",
        cookie_name="missing-cookie",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_check_fail.check(context) is False


def test_cookie_value_check(context):
    """Test the cookie check where the cookie and value matches."""
    cookie_value_check = CookieCheck(
        check_id="cookie_value_check",
        name="Test Cookie Check",
        cookie_name="test-simple-cookie1",
        cookie_value="test-val1",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_value_check.check(context) is True


def test_cookie_value_check_fail(context):
    """Test the cookie check where the cookie exists but has the wrong value."""
    cookie_value_check_fail = CookieCheck(
        check_id="cookie_value_check_fail",
        name="Test Cookie Check",
        cookie_name="test-simple-cookie1",
        cookie_value="wrong-value",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_value_check_fail.check(context) is False


def test_cookie_value_check_missing_cookie(context):
    """Test the cookie check where the cookie does not exist but has the wrong value."""
    cookie_value_check_missing_cookie = CookieCheck(
        check_id="cookie_value_check_missing_cookie",
        name="Test Cookie Check",
        cookie_name="missing-cookie",
        cookie_value="test-val1",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_value_check_missing_cookie.check(context) is False


def test_cookie_httponly_check(context):
    """Test the cookie HttpOnly check where the cookie is marked as HttpOnly."""
    cookie_httponly_check = CookieHttpOnlyCheck(
        check_id="cookie_httponly_check",
        name="Test Cookie HttpOnly Check",
        cookie_name="test-complex-cookie2",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_httponly_check.check(context) is True


def test_cookie_httponly_check_depends_on(context):
    """Test the cookie HttpOnly check where the depends on a test that hasn't run."""
    cookie_httponly_check = CookieHttpOnlyCheck(
        check_id="cookie_httponly_check",
        depends_on="cookie_check",
        name="Test Cookie HttpOnly Check",
        cookie_name="test-complex-cookie2",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    check_result = cookie_httponly_check.run(context, previous_results={})
    assert check_result.result.value == CheckResult.SKIPPED.value


def test_cookie_httponly_check_depends_on_skipped(context):
    """Test that a check depending on a skipped check is also skipped."""
    cookie_httponly_check = CookieHttpOnlyCheck(
        check_id="cookie_httponly_check",
        depends_on="cookie_check",
        name="Test Cookie HttpOnly Check",
        cookie_name="test-complex-cookie2",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    previous_results = {
        "cookie_check": CheckResponse(
            check_id="cookie_check",
            name="Cookie Check",
            result=CheckResult.SKIPPED,
            severity_score=SeverityWeight.NONE,
            message="Skipped",
        ),
    }
    check_result = cookie_httponly_check.run(context, previous_results=previous_results)
    assert check_result.check_id == "cookie_httponly_check"
    assert check_result.result == CheckResult.SKIPPED


def test_check_failure_result_info_skips_dependents(context_empty):
    """Test that a check with failure_result=INFO returns INFO and causes dependents to be skipped."""
    cookie_check = CookieCheck(
        check_id="cookie_check",
        name="Test Cookie Check",
        cookie_name="missing-cookie",
        success=True,
        severity=SeverityWeight.NONE,
        failure_result=CheckResult.INFO,
        success_message="ok",
        failure_message="not found",
    )
    dependent_check = CookieHttpOnlyCheck(
        check_id="cookie_httponly_check",
        depends_on="cookie_check",
        name="Test Cookie HttpOnly Check",
        cookie_name="missing-cookie",
        success=True,
        severity=SeverityWeight.LOW,
        success_message="ok",
        failure_message="fail",
    )

    cookie_result = cookie_check.run(context_empty, previous_results={})
    dependent_result = dependent_check.run(context_empty, previous_results={"cookie_check": cookie_result})

    assert cookie_result.result == CheckResult.INFO
    assert cookie_result.severity_score == SeverityWeight.NONE
    assert dependent_result.result == CheckResult.SKIPPED


def test_cookie_attributes_case_insensitive():
    """Test that cookie attribute names and SameSite values are matched case-insensitively."""

    def handler(request: PreparedRequest) -> Response:
        headers = [
            ("Set-Cookie", "lower-cookie=val1; Path=/; httponly; secure; samesite=lax"),
            ("Set-Cookie", "upper-cookie=val2; Path=/; HTTPONLY; SECURE; SAMESITE=STRICT"),
        ]
        return create_response(request, status_code=200, headers=headers)

    client = create_mock_client(handler)
    response = client.get(url)
    case_context = create_context(url=url, client=client, response=response)

    lower_httponly = CookieHttpOnlyCheck(
        check_id="lower_httponly",
        name="Lower HttpOnly",
        cookie_name="lower-cookie",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="ok",
        failure_message="fail",
    )
    upper_httponly = CookieHttpOnlyCheck(
        check_id="upper_httponly",
        name="Upper HttpOnly",
        cookie_name="upper-cookie",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="ok",
        failure_message="fail",
    )
    lower_samesite_default = CookieSameSiteCheck(
        check_id="lower_samesite_default",
        name="Lower SameSite Default",
        cookie_name="lower-cookie",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="ok",
        failure_message="fail",
    )
    lower_samesite_explicit = CookieSameSiteCheck(
        check_id="lower_samesite_explicit",
        name="Lower SameSite Explicit",
        cookie_name="lower-cookie",
        samesite_value="Lax",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="ok",
        failure_message="fail",
    )
    upper_samesite_explicit = CookieSameSiteCheck(
        check_id="upper_samesite_explicit",
        name="Upper SameSite Explicit",
        cookie_name="upper-cookie",
        samesite_value="Strict",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="ok",
        failure_message="fail",
    )

    assert lower_httponly.check(case_context) is True
    assert upper_httponly.check(case_context) is True
    assert lower_samesite_default.check(case_context) is True
    assert lower_samesite_explicit.check(case_context) is True
    assert upper_samesite_explicit.check(case_context) is True


def test_cookie_httponly_check_empty(context_empty):
    """Test the cookie HttpOnly check where there are no cookies."""
    cookie_httponly_check = CookieHttpOnlyCheck(
        check_id="cookie_httponly_check",
        name="Test Cookie HttpOnly Check",
        cookie_name="test-complex-cookie2",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_httponly_check.check(context_empty) is False


def test_cookie_httponly_check_fail(context):
    """Test the cookie HttpOnly check where the cookie is not marked as HttpOnly."""
    cookie_httponly_check_fail = CookieHttpOnlyCheck(
        check_id="cookie_httponly_check_fail",
        name="Test Cookie HttpOnly Check",
        cookie_name="test-simple-cookie1",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_httponly_check_fail.check(context) is False


def test_cookie_httponly_check_missing_cookie(context):
    """Test the cookie HttpOnly check where the cookie does not exist."""
    cookie_httponly_check_missing_cookie = CookieHttpOnlyCheck(
        check_id="cookie_httponly_check_missing_cookie",
        name="Test Cookie HttpOnly Check",
        cookie_name="missing-cookie",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_httponly_check_missing_cookie.check(context) is False


def test_cookie_samesite_check(context):
    """Test the cookie SameSite check where no attribute is given.

    This will check if the value is set to Lax or Strict.
    """
    cookie_samesite_check = CookieSameSiteCheck(
        check_id="cookie_samesite_check",
        name="Test Cookie SameSite Check",
        cookie_name="test-complex-cookie2",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_samesite_check.check(context) is True


def test_cookie_samesite_check_empty(context_empty):
    """Test the cookie SameSite check where no attribute is given.

    This will check if the value is set to Lax or Strict.
    """
    cookie_samesite_check_empty = CookieSameSiteCheck(
        check_id="cookie_samesite_check_empty",
        name="Test Cookie SameSite Check",
        cookie_name="test-complex-cookie2",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_samesite_check_empty.check(context_empty) is False


def test_cookie_samesite_strict_check(context):
    """Test the cookie SameSite check where the cookie is marked as SameSite=Strict."""
    cookie_samesite_strict_check = CookieSameSiteCheck(
        check_id="cookie_samesite_strict_check",
        name="Test Cookie SameSite Check",
        cookie_name="test-complex-cookie2",
        samesite_value="Strict",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_samesite_strict_check.check(context) is True


def test_cookie_samesite_strict_check_empty(context_empty):
    """Test the cookie SameSite check where the cookie is marked as SameSite=Strict."""
    cookie_samesite_strict_check = CookieSameSiteCheck(
        check_id="cookie_samesite_strict_check",
        name="Test Cookie SameSite Check",
        cookie_name="test-complex-cookie2",
        samesite_value="Strict",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_samesite_strict_check.check(context_empty) is False


def test_cookie_samesite_lax_check_fail(context):
    """Test the cookie SameSite check where the cookie is marked as SameSite=Lax."""
    cookie_samesite_lax_check_fail = CookieSameSiteCheck(
        check_id="cookie_samesite_lax_check_fail",
        name="Test Cookie SameSite Check",
        cookie_name="test-complex-cookie2",
        samesite_value="Lax",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_samesite_lax_check_fail.check(context) is False


def test_cookie_samesite_none_check_fail(context):
    """Test the cookie SameSite check where the cookie is marked as SameSite=Lax."""
    cookie_samesite_lax_check_fail = CookieSameSiteCheck(
        check_id="cookie_samesite_lax_check_fail",
        name="Test Cookie SameSite Check",
        cookie_name="test-complex-cookie2",
        samesite_value="None",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_samesite_lax_check_fail.check(context) is False


def test_cookie_samesite_check_fail_no_samesite(context):
    """Test the cookie SameSite check where the cookie has no SameSite attribute."""
    cookie_samesite_lax_check_fail = CookieSameSiteCheck(
        check_id="cookie_samesite_lax_check_fail",
        name="Test Cookie SameSite Check",
        cookie_name="test-simple-cookie1",
        samesite_value="None",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_samesite_lax_check_fail.check(context) is False


def test_cookie_samesite_check_fail_missing_cookie(context):
    """Test the cookie SameSite check where the cookie is missing."""
    cookie_samesite_check_fail_missing_cookie = CookieSameSiteCheck(
        check_id="cookie_samesite_check_fail_missing_cookie",
        name="Test Cookie SameSite Check",
        cookie_name="missing-cookie",
        samesite_value="None",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_samesite_check_fail_missing_cookie.check(context) is False


def test_cookie_secure_check(context):
    """Test the cookie Secure check where the cookie is marked as Secure."""
    cookie_secure_check = CookieSecureCheck(
        check_id="cookie_secure_check",
        name="Test Cookie Secure Check",
        cookie_name="test-complex-cookie2",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_secure_check.check(context) is True


def test_cookie_secure_check_empty(context_empty):
    """Test the cookie Secure check where the cookie is marked as Secure."""
    cookie_secure_check = CookieSecureCheck(
        check_id="cookie_secure_check",
        name="Test Cookie Secure Check",
        cookie_name="test-complex-cookie2",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_secure_check.check(context_empty) is False


def test_cookie_secure_check_fail(context):
    """Test the cookie Secure check where the cookie is not marked as Secure."""
    cookie_secure_check_fail = CookieSecureCheck(
        check_id="cookie_secure_check_fail",
        name="Test Cookie Secure Check",
        cookie_name="test-simple-cookie1",
        success=False,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_secure_check_fail.check(context) is False


def test_cookie_secure_check_fail_missing_cookie(context):
    """Test the cookie Secure check where the cookie is missing."""
    cookie_secure_check_fail_missing_cookie = CookieSecureCheck(
        check_id="cookie_secure_check_fail_missing_cookie",
        name="Test Cookie Secure Check",
        cookie_name="missing-cookie",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert cookie_secure_check_fail_missing_cookie.check(context) is False


def test_header_check(context):
    """Test the header check where the header exists."""
    header_check = HeaderCheck(
        check_id="header_check",
        name="Test Header Check",
        header_name="test-header-name",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert header_check.check(context) is True


def test_header_check_fail(context):
    """Test the header check where the header does not exist."""
    header_check_fail = HeaderCheck(
        check_id="header_check_fail",
        name="Test Header Check",
        header_name="missing-header-name",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert header_check_fail.check(context) is False


def test_header_value_check(context):
    """Test the header value check where the header and value matches."""
    header_value_check = HeaderCheck(
        check_id="header_value_check",
        name="Test Header Check",
        header_name="test-header-name",
        header_value="test-header-value",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert header_value_check.check(context) is True


def test_header_value_check_fail(context):
    """Test the header value check where the header exists but has the wrong value."""
    header_value_check_fail = HeaderCheck(
        check_id="header_value_check_fail",
        name="Test Header Check",
        header_name="test-header-name",
        header_value="incorrect-value",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert header_value_check_fail.check(context) is False


def test_header_value_check_missing_header(context):
    """Test the header value check where the header does not exist but the value is correct."""
    header_value_check_missing_header = HeaderCheck(
        check_id="header_value_check_missing_header",
        name="Test Header Check",
        header_name="missing-header-name",
        header_value="test-header-value",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert header_value_check_missing_header.check(context) is False


def test_header_allowed_values_check(context):
    """Test the header check with allowed_values matching case-insensitively."""
    header_check = HeaderCheck(
        check_id="header_allowed_values_check",
        name="Test Header Allowed Values Check",
        header_name="test-header-name",
        allowed_values=("OTHER-VALUE", "TEST-HEADER-VALUE"),
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="Test failure message",
    )

    assert header_check.check(context) is True


def test_header_allowed_values_check_fail(context):
    """Test the header check where the header value is not in allowed_values."""
    header_check = HeaderCheck(
        check_id="header_allowed_values_check_fail",
        name="Test Header Allowed Values Check",
        header_name="test-header-name",
        allowed_values=("value-a", "value-b"),
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="Test failure message",
    )

    assert header_check.check(context) is False


def test_header_contains_check(context):
    """Test the header check with contains matching case-insensitively."""
    header_check = HeaderCheck(
        check_id="header_contains_check",
        name="Test Header Contains Check",
        header_name="test-header-name",
        contains="HEADER-VAL",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="Test failure message",
    )

    assert header_check.check(context) is True


def test_header_contains_check_fail(context):
    """Test the header check where the header value does not contain the substring."""
    header_check = HeaderCheck(
        check_id="header_contains_check_fail",
        name="Test Header Contains Check",
        header_name="test-header-name",
        contains="not-present",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="Test failure message",
    )

    assert header_check.check(context) is False


def test_header_pattern_check(context):
    """Test the header check with a regex pattern matching case-insensitively."""
    header_check = HeaderCheck(
        check_id="header_pattern_check",
        name="Test Header Pattern Check",
        header_name="test-header-name",
        pattern=r"^TEST-HEADER-\w+$",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="Test failure message",
    )

    assert header_check.check(context) is True


def test_header_pattern_check_fail(context):
    """Test the header check where the header value does not match the regex pattern."""
    header_check = HeaderCheck(
        check_id="header_pattern_check_fail",
        name="Test Header Pattern Check",
        header_name="test-header-name",
        pattern=r"^other-\d+$",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="Test failure message",
    )

    assert header_check.check(context) is False


def test_header_check_conflicting_modes():
    """Test that configuring multiple header value matching modes raises ValueError."""
    with pytest.raises(ValueError):
        HeaderCheck(
            check_id="header_check_conflicting",
            name="Test Conflicting Modes",
            header_name="test-header-name",
            header_value="test-header-value",
            allowed_values=("test-header-value",),
            success=True,
            severity=SeverityWeight.MEDIUM,
            success_message="Test success message",
            failure_message="Test failure message",
        )

    with pytest.raises(ValueError):
        HeaderCheck(
            check_id="header_check_conflicting_contains",
            name="Test Conflicting Modes",
            header_name="test-header-name",
            allowed_values=("test-header-value",),
            contains="header",
            success=True,
            severity=SeverityWeight.MEDIUM,
            success_message="Test success message",
            failure_message="Test failure message",
        )

    with pytest.raises(ValueError):
        HeaderCheck(
            check_id="header_check_conflicting_pattern",
            name="Test Conflicting Modes",
            header_name="test-header-name",
            contains="header",
            pattern=r"header",
            success=True,
            severity=SeverityWeight.MEDIUM,
            success_message="Test success message",
            failure_message="Test failure message",
        )


def test_path_check(context):
    """Test the path check where the response is 200."""
    path_check = PathCheck(
        check_id="path_check",
        name="Test Path Check",
        path="/test/path",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert path_check.check(context) is True


def test_path_check_fail(context):
    """Test the path check where the response is 200 but checking for 404."""
    path_check_fail = PathCheck(
        check_id="path_check_fail",
        name="Test Path Check",
        path="/test/path",
        status_code=404,
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert path_check_fail.check(context) is False


def test_path_check_404(context_404):
    """Test the path check where the response is 404."""
    path_check_404 = PathCheck(
        check_id="path_check_404",
        name="Test Path Check",
        path="/test/path",
        status_code=404,
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert path_check_404.check(context_404) is True


def test_path_check_404_fail(context_404):
    """Test the path check where the response is 404 but no status code is provided (i.e. 200)."""
    path_check_404_fail = PathCheck(
        check_id="path_check_404_fail",
        name="Test Path Check",
        path="/test/path",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert path_check_404_fail.check(context_404) is False


def test_scheme_check(context):
    """Test the scheme check where the start and end scheme is https."""
    scheme_check = SchemeCheck(
        check_id="scheme_check",
        name="Test Scheme Check",
        start_scheme="https",
        end_scheme="https",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert scheme_check.check(context) is True


def test_scheme_check_http(context):
    """Test the scheme check where the start and end scheme is https."""
    scheme_check = SchemeCheck(
        check_id="scheme_check",
        name="Test Scheme Check",
        start_scheme="http",
        end_scheme="http",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert scheme_check.check(context) is True


def test_scheme_check_fail_https_http(context_redirect):
    """Test the scheme check where the start scheme is https and end scheme is http."""
    scheme_check_fail_https_http = SchemeCheck(
        check_id="scheme_check_fail_https_http",
        name="Test Scheme Check",
        start_scheme="https",
        end_scheme="http",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert scheme_check_fail_https_http.check(context_redirect) is False


def test_scheme_check_fail_http_https(context_redirect):
    """Test the scheme check where the start scheme is http and end scheme is https."""
    scheme_check_fail_http_https = SchemeCheck(
        check_id="scheme_check_fail_http_https",
        name="Test Scheme Check",
        start_scheme="http",
        end_scheme="https",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="Test success message",
        failure_message="""Test failure message""",
    )

    assert scheme_check_fail_http_https.check(context_redirect) is True


def test_scheme_check_fails_on_error_status():
    """Test that SchemeCheck returns False when the scheme request returns a non-2xx status."""

    def handler(request: PreparedRequest) -> Response:
        assert isinstance(request.url, str)
        if urlsplit(request.url).scheme == "https":
            return create_response(request, status_code=500, content="Server error")
        return create_response(request, status_code=200, content="OK")

    client = create_mock_client(handler)
    response = client.get("http://example.com")
    http_context = create_context(url="http://example.com", client=client, response=response)

    https_check = SchemeCheck(
        check_id="https_check",
        name="HTTPS Check",
        start_scheme="https",
        end_scheme="https",
        success=True,
        severity=SeverityWeight.HIGH,
        success_message="ok",
        failure_message="fail",
    )

    assert https_check.check(http_context) is False


def test_path_and_content_checks_use_response_url():
    """Test that PathCheck and ContentCheck resolve paths against context.response_url."""
    requested_urls = []

    def handler(request: PreparedRequest) -> Response:
        assert isinstance(request.url, str)
        requested_urls.append(request.url)
        request_url = urlsplit(request.url)
        if request_url.scheme == "http" and request_url.netloc == "example.com":
            return create_response(
                request,
                status_code=301,
                headers={"Location": "https://www.example.com/"},
            )
        return create_response(request, status_code=200, content="Found on www")

    client = create_mock_client(handler)
    initial_response = client.get("http://example.com")
    redirected_context = create_context(url="http://example.com", client=client, response=initial_response)

    path_check = PathCheck(
        check_id="path_check",
        name="Path Check",
        path="/admin",
        success=True,
        severity=SeverityWeight.HIGH,
        success_message="ok",
        failure_message="fail",
    )
    content_check = ContentCheck(
        check_id="content_check",
        name="Content Check",
        path="/page",
        content="Found on www",
        success=True,
        severity=SeverityWeight.MEDIUM,
        success_message="ok",
        failure_message="fail",
    )

    assert path_check.check(redirected_context) is True
    assert content_check.check(redirected_context) is True
    assert "https://www.example.com/admin" in requested_urls
    assert "https://www.example.com/page" in requested_urls
    assert "http://example.com/admin" not in requested_urls
    assert "http://example.com/page" not in requested_urls
