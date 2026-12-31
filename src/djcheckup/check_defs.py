"""Check definitions."""

from djcheckup.checks import (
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
)

admin_check = PathCheck(
    check_id="admin_check",
    depends_on="not_found_check",
    name="Is your Django admin site exposed at the default URL?",
    path="/admin/",
    success=False,
    severity=SeverityWeight.HIGH,
    success_message="""
Your Django admin site is not exposed at the default URL. This reduces the risk of automated attacks.
""",
    failure_message="""
Your Django admin site is accessible at the default URL (`/admin/`).

Best practice is to restrict admin access to trusted IPs, use strong authentication, and change the admin URL to a
non-default, unguessable value. Never expose the admin over HTTP; always use HTTPS.

Reference:
- [Django Admin Docs](https://docs.djangoproject.com/en/stable/ref/contrib/admin/#adminsite-objects)
""",
)


content_type_nosniff_check = HeaderCheck(
    check_id="content_type_nosniff_check",
    name="Is the X-Content-Type-Options header set to nosniff?",
    header_name="X-Content-Type-Options",
    header_value="nosniff",
    success=True,
    severity=SeverityWeight.MEDIUM,
    success_message="X-Content-Type-Options header is set to nosniff, helping prevent MIME-sniffing attacks.",
    failure_message="""
Your site does not send `X-Content-Type-Options: nosniff`. Without it, browsers may guess (sniff) the content type
of responses, which can enable cross-site scripting (XSS) attacks via uploaded or user-controlled content.

Ensure Django's `SecurityMiddleware` is enabled and `SECURE_CONTENT_TYPE_NOSNIFF = True` (the default) is set in your
Django settings, or configure the header in your web server.

Reference:
- [Django Security Settings](https://docs.djangoproject.com/en/stable/ref/settings/#secure-content-type-nosniff)
- [MDN: X-Content-Type-Options](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/X-Content-Type-Options)
""",
)


coop_header_check = HeaderCheck(
    check_id="coop_header_check",
    name="Is the Cross-Origin-Opener-Policy (COOP) header set?",
    header_name="Cross-Origin-Opener-Policy",
    allowed_values=("same-origin", "same-origin-allow-popups"),
    success=True,
    severity=SeverityWeight.LOW,
    success_message=(
        "Cross-Origin-Opener-Policy header is set to a safe value, helping isolate your site from cross-origin windows."
    ),
    failure_message="""
Your site does not send a valid `Cross-Origin-Opener-Policy` header (`same-origin` or `same-origin-allow-popups`).
Setting COOP helps isolate your browsing context from cross-origin popups and defends against XS-Leaks and Spectre-style
attacks.

Ensure Django's `SecurityMiddleware` is enabled and `SECURE_CROSS_ORIGIN_OPENER_POLICY` is set to `'same-origin'` (the
default) or `'same-origin-allow-popups'` in your Django settings.

Reference:
- [Django Security Settings](https://docs.djangoproject.com/en/stable/ref/settings/#secure-cross-origin-opener-policy)
- [MDN: Cross-Origin-Opener-Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Cross-Origin-Opener-Policy)
""",
)


csp_header_check = HeaderCheck(
    check_id="csp_header_check",
    name="Is a Content-Security-Policy (CSP) header set?",
    header_name="Content-Security-Policy",
    success=True,
    severity=SeverityWeight.MEDIUM,
    success_message="Content-Security-Policy header is set, helping protect against XSS and content injection attacks.",
    failure_message="""
Your site does not send a `Content-Security-Policy` (CSP) header. A CSP restricts which scripts, styles, and resources
browsers are allowed to load, providing strong defense-in-depth against cross-site scripting (XSS) and data injection.

Configure CSP using Django 6.0's built-in `ContentSecurityPolicyMiddleware` (`SECURE_CSP`), the `django-csp` package
for earlier Django versions, or your web server.

Reference:
- [Django Content Security Policy](https://docs.djangoproject.com/en/stable/ref/csp/)
- [MDN: Content Security Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP)
""",
)


csrf_check = CookieCheck(
    check_id="csrf_check",
    name="Is a CSRF cookie set?",
    cookie_name="csrftoken",
    success=True,
    severity=SeverityWeight.NONE,
    failure_result=CheckResult.INFO,
    success_message="CSRF cookie detected. Your site is protected against cross-site request forgery attacks.",
    failure_message="""
No CSRF cookie was found on this page, so CSRF cookie settings (`Secure`, `SameSite`, `HttpOnly`) could not be
checked. This is normal if this page does not render a POST form — try scanning a page that includes a form (such as
your login or contact page) to test your CSRF cookie settings.

Reference:
- [Django CSRF Protection](https://docs.djangoproject.com/en/stable/ref/csrf/)
""",
)


csrf_httponly_check = CookieHttpOnlyCheck(
    check_id="csrf_httponly_check",
    depends_on="csrf_check",
    name="Is the CSRF cookie HttpOnly?",
    cookie_name="csrftoken",
    success=True,
    severity=SeverityWeight.LOW,
    success_message="Your CSRF cookie is marked as HttpOnly, which helps prevent some XSS attacks.",
    failure_message="""
Your CSRF cookie is not marked as HttpOnly. While Django does not set this by default
(to allow JavaScript access for some use cases), setting HttpOnly can help mitigate certain XSS risks.
Consider your application's needs before enabling this.

Reference:
- [Django CSRF Cookie Settings](https://docs.djangoproject.com/en/stable/ref/settings/#csrf-cookie-httponly)
""",
)


csrf_samesite_check = CookieSameSiteCheck(
    check_id="csrf_samesite_check",
    depends_on="csrf_check",
    name="Does the CSRF cookie have a SameSite flag?",
    cookie_name="csrftoken",
    success=True,
    severity=SeverityWeight.HIGH,
    success_message="""
CSRF cookie is marked as SameSite=Lax or SameSite=Strict, which helps prevent CSRF attacks via cross-site requests.
    """,
    failure_message="""
Your CSRF cookie is not marked as SameSite=Lax or SameSite=Strict. This increases the risk of CSRF attacks.
Set `CSRF_COOKIE_SAMESITE = 'Lax'` (or `'Strict'`) in your Django settings.

Reference:
- [Django CSRF Settings](https://docs.djangoproject.com/en/stable/ref/settings/#csrf-cookie-samesite)
""",
)


csrf_secure_check = CookieSecureCheck(
    check_id="csrf_secure_check",
    depends_on="csrf_check",
    name="Is the CSRF cookie Secure?",
    cookie_name="csrftoken",
    success=True,
    severity=SeverityWeight.HIGH,
    success_message="CSRF cookie is marked as Secure. It will only be sent over HTTPS.",
    failure_message="""
Your CSRF cookie is not marked as Secure. This means it could be sent over unencrypted HTTP,
exposing it to interception. Set `CSRF_COOKIE_SECURE = True` in your Django settings.

Reference:
- [Django CSRF Settings](https://docs.djangoproject.com/en/stable/ref/settings/#csrf-cookie-secure)
""",
)


not_found_check = PathCheck(
    check_id="not_found_check",
    name="Does your site return a 404 for non-existent pages?",
    path="/a/b/c/d/e/f/g/h/i/j/xyz/",
    status_code=404,
    success=True,
    severity=SeverityWeight.MEDIUM,
    success_message="Your site correctly returns a 404 error for non-existent pages.",
    failure_message="""
Your site does not return a 404 error for non-existent pages. This may indicate a misconfiguration or a custom error
handler that does not set the correct status code.
Ensure your web server and Django app return 404 for missing resources.

Reference:
- [Django Custom Error Views](https://docs.djangoproject.com/en/stable/topics/http/views/#customizing-error-views)
""",
)


debug_check = ContentCheck(
    check_id="debug_check",
    depends_on="not_found_check",
    name="Is Django DEBUG mode disabled?",
    path="/a/b/c/d/e/f/g/h/i/j/xyz/",
    content="DEBUG = True",
    success=False,
    severity=SeverityWeight.CRITICAL,
    success_message="Django DEBUG mode is disabled. This is essential for production security.",
    failure_message="""
Your site appears to have Django's DEBUG mode enabled. This exposes sensitive information and should never be used in
production. Set `DEBUG = False` in your settings.

Reference:
- [Django Deployment Checklist](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/#debug)
""",
)


debug_toolbar_check = ContentCheck(
    check_id="debug_toolbar_check",
    name="Is Django Debug Toolbar disabled?",
    content='id="djDebug"',
    success=False,
    severity=SeverityWeight.CRITICAL,
    success_message="Django Debug Toolbar was not detected on this page.",
    failure_message="""
Django Debug Toolbar appears to be active on this site (`id="djDebug"` was found in the response HTML). Leaving
`django-debug-toolbar` enabled in production can expose SQL queries, settings, headers, and internal application
details.

Remove `debug_toolbar` from your production `INSTALLED_APPS` and `MIDDLEWARE`, or ensure it is only loaded when
`DEBUG = True`.

Reference:
- [Django Debug Toolbar Installation](https://django-debug-toolbar.readthedocs.io/en/latest/installation.html)
""",
)


dev_server_check = HeaderCheck(
    check_id="dev_server_check",
    name="Is your site running on Django's development server?",
    header_name="Server",
    contains="WSGIServer/",
    success=False,
    severity=SeverityWeight.CRITICAL,
    success_message="Your site is not serving responses with Django's development server.",
    failure_message="""
Your site appears to be running Django's built-in development server (`Server` header contains `WSGIServer/`).
`manage.py runserver` is not designed for production security, concurrency, or reliability.

Deploy your application behind a production WSGI/ASGI server such as Gunicorn, uWSGI, Daphne, or Uvicorn.

Reference:
- [How to Deploy Django](https://docs.djangoproject.com/en/stable/howto/deployment/)
""",
)


env_exposure_check = ContentCheck(
    check_id="env_exposure_check",
    name="Is the .env file exposed?",
    path="/.env",
    pattern=r"(?m)^(?:export\s+)?[A-Z][A-Z0-9_]{2,}=\S",
    success=False,
    severity=SeverityWeight.CRITICAL,
    success_message="No publicly accessible .env file was detected at the site root.",
    failure_message="""
A `.env` file appears to be publicly accessible at `/.env`. In Django projects, `.env` files commonly store
`SECRET_KEY`, `DATABASE_URL`, and third-party API credentials.

Configure your web server to serve only `STATIC_ROOT` and `MEDIA_ROOT` (never your project root `BASE_DIR`), block
access to dotfiles (e.g. `location ~ /\\. { deny all; }` in Nginx), and inject secrets via environment variables rather
than storing `.env` files in web-accessible directories. Rotate `SECRET_KEY` and any credentials contained in the
exposed file immediately.

Reference:
- [Django Deployment Checklist: SECRET_KEY](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/#secret-key)
""",
)


git_exposure_check = ContentCheck(
    check_id="git_exposure_check",
    name="Is the .git directory exposed?",
    path="/.git/HEAD",
    pattern=r"\Aref: refs/\S+\s*\Z",
    success=False,
    severity=SeverityWeight.CRITICAL,
    success_message="No publicly accessible .git directory was detected at the site root.",
    failure_message="""
Your site's `.git` metadata appears to be publicly accessible at `/.git/HEAD`. Attackers can use an exposed `.git`
directory to reconstruct your source code, `settings.py`, and commit history.

Configure your web server to serve only `STATIC_ROOT` and `MEDIA_ROOT` (never your repository root), deny access to
dotfiles, and exclude `.git` from deploy artifacts and Docker images (`.dockerignore`). If `.git` was exposed, treat
any secrets in the repository or its history as compromised and rotate them immediately.

Reference:
- [Django Deployment Checklist](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/)
""",
)


hsts_header_check = HeaderCheck(
    check_id="hsts_header_check",
    depends_on="https_check",
    name="Is the Strict-Transport-Security (HSTS) header set?",
    header_name="Strict-Transport-Security",
    pattern=r'(?:^|;\s*)max-age\s*=\s*"?0*[1-9]\d*"?(?:\s*;|$)',
    success=True,
    severity=SeverityWeight.HIGH,
    success_message="Strict-Transport-Security header is set. Your site enforces HTTPS for all visitors.",
    failure_message="""
Your site does not send a valid Strict-Transport-Security (HSTS) header with a positive `max-age` (it is either
missing or disabled with `max-age=0`). This means browsers may allow users to visit your site over HTTP, exposing
them to downgrade attacks.

Set `SECURE_HSTS_SECONDS` to a positive value in your Django settings (and `SECURE_PROXY_SSL_HEADER` if Django is
behind a TLS-terminating reverse proxy), or configure the header in your web server. If a reverse proxy or CDN is
sending `max-age=0`, remove that override so HSTS is not disabled.

Reference:
- [Django Security Settings](https://docs.djangoproject.com/en/stable/ref/settings/#secure-hsts-seconds)
- [MDN: Strict-Transport-Security](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Strict-Transport-Security)
""",
)


http_check = SchemeCheck(
    check_id="http_check",
    name="Does your site redirect all HTTP traffic to HTTPS?",
    start_scheme="http",
    end_scheme="https",
    success=True,
    severity=SeverityWeight.HIGH,
    success_message="All HTTP traffic is redirected to HTTPS. This is essential for security.",
    failure_message="""
Your site does not redirect HTTP traffic to HTTPS. This exposes users to man-in-the-middle attacks. Ensure your web
server or CDN is configured to redirect all HTTP requests to HTTPS.

Reference:
- [Django Security Settings](https://docs.djangoproject.com/en/stable/ref/settings/#secure-ssl-redirect)
- [Django Deployment Checklist: HTTPS](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/#https)
""",
)


https_check = SchemeCheck(
    check_id="https_check",
    name="Is your site accessible via HTTPS?",
    start_scheme="https",
    end_scheme="https",
    success=True,
    severity=SeverityWeight.HIGH,
    success_message="Your site is accessible via HTTPS. All sensitive data is encrypted in transit.",
    failure_message="""
Your site is not accessible via HTTPS. This exposes all traffic to interception and tampering. Obtain and install a
valid TLS certificate and configure your web server to serve HTTPS.

Reference:
- [Django Deployment Checklist: HTTPS](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/#https)
- [Let's Encrypt: Getting Started](https://letsencrypt.org/getting-started/)
""",
)


login_check = PathCheck(
    check_id="login_check",
    depends_on="not_found_check",
    name="Is your login page exposed at a default or guessable URL?",
    path="/accounts/login/",
    success=False,
    severity=SeverityWeight.LOW,
    success_message="Login page is not exposed at the default URL. This reduces the risk of automated attacks.",
    failure_message="""
Your login page is accessible at the default URL (`/accounts/login/`). If your site does not need a publicly
discoverable login page, consider moving it to a non-default path or disabling it. If it is intentionally public,
always require HTTPS and use strong authentication, MFA, and rate limiting to defend against brute-force attacks.
""",
)


referrer_policy_check = HeaderCheck(
    check_id="referrer_policy_check",
    name="Is a safe Referrer-Policy header set?",
    header_name="Referrer-Policy",
    allowed_values=(
        "no-referrer",
        "same-origin",
        "strict-origin",
        "strict-origin-when-cross-origin",
    ),
    success=True,
    severity=SeverityWeight.MEDIUM,
    success_message="Referrer-Policy header is set to a safe policy, limiting URL information leaked to third parties.",
    failure_message="""
Your site does not send a safe `Referrer-Policy` header (`no-referrer`, `same-origin`, `strict-origin`, or
`strict-origin-when-cross-origin`). Without a safe policy, sensitive paths or query parameters may be leaked in the
`Referer` header when users navigate to external sites.

Ensure Django's `SecurityMiddleware` is enabled and `SECURE_REFERRER_POLICY` is set to `'same-origin'` (the default)
or `'strict-origin-when-cross-origin'` in your Django settings.

Reference:
- [Django Security Settings](https://docs.djangoproject.com/en/stable/ref/settings/#secure-referrer-policy)
- [MDN: Referrer-Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Referrer-Policy)
""",
)


sessionid_cookie_check = CookieCheck(
    check_id="sessionid_cookie_check",
    name="Is the sessionid cookie set?",
    cookie_name="sessionid",
    success=True,
    severity=SeverityWeight.NONE,
    failure_result=CheckResult.INFO,
    success_message="Session cookie is set. User sessions are being managed securely.",
    failure_message="""
No sessionid cookie was found on this page, so session cookie settings (`Secure`, `SameSite`, `HttpOnly`) could not be
checked. This is normal for anonymous visitors on pages that do not write to the session.

Reference:
- [Django Sessions](https://docs.djangoproject.com/en/stable/topics/http/sessions/)
""",
)


sessionid_httponly_check = CookieHttpOnlyCheck(
    check_id="sessionid_httponly_check",
    depends_on="sessionid_cookie_check",
    name="Is the sessionid cookie HttpOnly?",
    cookie_name="sessionid",
    success=True,
    severity=SeverityWeight.HIGH,
    success_message="Sessionid cookie is marked as HttpOnly. This helps prevent access from JavaScript.",
    failure_message="""
Your sessionid cookie is not marked as HttpOnly. This increases the risk of session theft via XSS.
Set `SESSION_COOKIE_HTTPONLY = True` in your Django settings.

Reference:
- [Django Session Security](https://docs.djangoproject.com/en/stable/ref/settings/#session-cookie-httponly)
""",
)


sessionid_samesite_check = CookieSameSiteCheck(
    check_id="sessionid_samesite_check",
    depends_on="sessionid_cookie_check",
    name="Does the sessionid cookie have a SameSite flag?",
    cookie_name="sessionid",
    success=True,
    severity=SeverityWeight.HIGH,
    success_message="Sessionid cookie is marked as SameSite=Lax or SameSite=Strict. This helps prevent CSRF attacks.",
    failure_message="""
Your sessionid cookie is not marked as SameSite=Lax or SameSite=Strict. This increases the risk of CSRF attacks.
Set `SESSION_COOKIE_SAMESITE = 'Lax'` (or `'Strict'`) in your Django settings.

Reference:
- [Django Session Security](https://docs.djangoproject.com/en/stable/ref/settings/#session-cookie-samesite)
""",
)


sessionid_secure_check = CookieSecureCheck(
    check_id="sessionid_secure_check",
    depends_on="sessionid_cookie_check",
    name="Is the sessionid cookie Secure?",
    cookie_name="sessionid",
    success=True,
    severity=SeverityWeight.HIGH,
    success_message="Sessionid cookie is marked as Secure. It will only be sent over HTTPS.",
    failure_message="""
Your sessionid cookie is not marked as Secure. This means it could be sent over unencrypted HTTP, exposing it to
interception. Set `SESSION_COOKIE_SECURE = True` in your Django settings.

Reference:
- [Django Session Security](https://docs.djangoproject.com/en/stable/ref/settings/#session-cookie-secure)
""",
)


xframe_header_check = HeaderCheck(
    check_id="xframe_header_check",
    name="Is the X-Frame-Options header set?",
    header_name="X-Frame-Options",
    allowed_values=("DENY", "SAMEORIGIN"),
    success=True,
    severity=SeverityWeight.HIGH,
    success_message=(
        "X-Frame-Options header is set to DENY or SAMEORIGIN. Your site is protected against clickjacking attacks."
    ),
    failure_message="""
Your site does not send a valid `X-Frame-Options` header (`DENY` or `SAMEORIGIN`). This allows your site to be
embedded in iframes, making it vulnerable to clickjacking. Set this header in your web server or via Django's
`XFrameOptionsMiddleware` (`X_FRAME_OPTIONS = 'DENY'` or `'SAMEORIGIN'`).

Reference:
- [Django Clickjacking Protection](https://docs.djangoproject.com/en/stable/ref/clickjacking/)
- [MDN: X-Frame-Options](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/X-Frame-Options)
""",
)


all_checks = [
    not_found_check,
    admin_check,
    content_type_nosniff_check,
    coop_header_check,
    csp_header_check,
    csrf_check,
    csrf_httponly_check,
    csrf_samesite_check,
    csrf_secure_check,
    debug_check,
    debug_toolbar_check,
    dev_server_check,
    env_exposure_check,
    git_exposure_check,
    http_check,
    https_check,
    hsts_header_check,
    login_check,
    referrer_policy_check,
    sessionid_cookie_check,
    sessionid_httponly_check,
    sessionid_secure_check,
    sessionid_samesite_check,
    xframe_header_check,
]
