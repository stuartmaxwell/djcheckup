# DJ Checkup

## Overview

DJ Checkup is a security scanner for Django sites. This package provides a command-line interface to run the security
checks against your Django site. These are the same checks that are used by the DJ Checkup website at
<https://djcheckup.com>.

## Installation

This works best when installed with `pipx` or `uv tool`.

```bash
# With pipx:
pipx install djcheckup

# Or with uv:
uv tool install djcheckup
```

With uv, you can also run the tool without installing it first:

```bash
# With uvx:
uvx djcheckup https://yourdjangosite.com
```

## Usage

Run the `djcheckup` command-line utility with the URL of your Django site.
This will make several outbound requests from your computer to the website you are checking.

After a few seconds, you'll see a nicely formatted report in your terminal:

```text
╭──────────────────────────────────────────────────────────────────────────────╮
│                 DJ Checkup Results for https://djcheckup.com                 │
│ ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓ │
│ ┃ Check                        ┃ Result     ┃ Message                      ┃ │
│ ┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩ │
│ │ Can I connect to your site?  │ 🟢 Success │ Connected to your site       │ │
│ │                              │            │ successfully.                │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Does your site return a 404  │ 🟢 Success │ Your site correctly returns  │ │
│ │ for non-existent pages?      │            │ a 404 error for non-existent │ │
│ │                              │            │ pages.                       │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is your Django admin site    │ 🟢 Success │ Your Django admin site is    │ │
│ │ exposed at the default URL?  │            │ not exposed at the default   │ │
│ │                              │            │ URL. This reduces the risk   │ │
│ │                              │            │ of automated attacks.        │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is the                       │ 🟢 Success │ X-Content-Type-Options       │ │
│ │ X-Content-Type-Options       │            │ header is set to nosniff,    │ │
│ │ header set to nosniff?       │            │ helping prevent              │ │
│ │                              │            │ MIME-sniffing attacks.       │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is the                       │ 🟢 Success │ Cross-Origin-Opener-Policy   │ │
│ │ Cross-Origin-Opener-Policy   │            │ header is set to a safe      │ │
│ │ (COOP) header set?           │            │ value, helping isolate your  │ │
│ │                              │            │ site from cross-origin       │ │
│ │                              │            │ windows.                     │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is a Content-Security-Policy │ 🟢 Success │ Content-Security-Policy      │ │
│ │ (CSP) header set?            │            │ header is set, helping       │ │
│ │                              │            │ protect against XSS and      │ │
│ │                              │            │ content injection attacks.   │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is a CSRF cookie set?        │ 🔵 Info    │ No CSRF cookie was found on  │ │
│ │                              │            │ this page, so CSRF cookie    │ │
│ │                              │            │ settings (Secure, SameSite,  │ │
│ │                              │            │ HttpOnly) could not be       │ │
│ │                              │            │ checked. This is normal if   │ │
│ │                              │            │ this page does not render a  │ │
│ │                              │            │ POST form — try scanning a   │ │
│ │                              │            │ page that includes a form    │ │
│ │                              │            │ (such as your login or       │ │
│ │                              │            │ contact page) to test your   │ │
│ │                              │            │ CSRF cookie settings.        │ │
│ │                              │            │                              │ │
│ │                              │            │ Reference:                   │ │
│ │                              │            │                              │ │
│ │                              │            │  • Django CSRF Protection    │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is the CSRF cookie HttpOnly? │ 🟡 Skipped │ Check skipped due to unmet   │ │
│ │                              │            │ dependency: csrf_check       │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Does the CSRF cookie have a  │ 🟡 Skipped │ Check skipped due to unmet   │ │
│ │ SameSite flag?               │            │ dependency: csrf_check       │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is the CSRF cookie Secure?   │ 🟡 Skipped │ Check skipped due to unmet   │ │
│ │                              │            │ dependency: csrf_check       │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is Django DEBUG mode         │ 🟢 Success │ Django DEBUG mode is         │ │
│ │ disabled?                    │            │ disabled. This is essential  │ │
│ │                              │            │ for production security.     │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is Django Debug Toolbar      │ 🟢 Success │ Django Debug Toolbar was not │ │
│ │ disabled?                    │            │ detected on this page.       │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is your site running on      │ 🟢 Success │ Your site is not serving     │ │
│ │ Django's development server? │            │ responses with Django's      │ │
│ │                              │            │ development server.          │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is the .env file exposed?    │ 🟢 Success │ No publicly accessible .env  │ │
│ │                              │            │ file was detected at the     │ │
│ │                              │            │ site root.                   │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is the .git directory        │ 🟢 Success │ No publicly accessible .git  │ │
│ │ exposed?                     │            │ directory was detected at    │ │
│ │                              │            │ the site root.               │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Does your site redirect all  │ 🟢 Success │ All HTTP traffic is          │ │
│ │ HTTP traffic to HTTPS?       │            │ redirected to HTTPS. This is │ │
│ │                              │            │ essential for security.      │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is your site accessible via  │ 🟢 Success │ Your site is accessible via  │ │
│ │ HTTPS?                       │            │ HTTPS. All sensitive data is │ │
│ │                              │            │ encrypted in transit.        │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is the                       │ 🟢 Success │ Strict-Transport-Security    │ │
│ │ Strict-Transport-Security    │            │ header is set. Your site     │ │
│ │ (HSTS) header set?           │            │ enforces HTTPS for all       │ │
│ │                              │            │ visitors.                    │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is your login page exposed   │ 🟢 Success │ Login page is not exposed at │ │
│ │ at a default or guessable    │            │ the default URL. This        │ │
│ │ URL?                         │            │ reduces the risk of          │ │
│ │                              │            │ automated attacks.           │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is a safe Referrer-Policy    │ 🟢 Success │ Referrer-Policy header is    │ │
│ │ header set?                  │            │ set to a safe policy,        │ │
│ │                              │            │ limiting URL information     │ │
│ │                              │            │ leaked to third parties.     │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is the sessionid cookie set? │ 🟢 Success │ Session cookie is set. User  │ │
│ │                              │            │ sessions are being managed   │ │
│ │                              │            │ securely.                    │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is the sessionid cookie      │ 🟢 Success │ Sessionid cookie is marked   │ │
│ │ HttpOnly?                    │            │ as HttpOnly. This helps      │ │
│ │                              │            │ prevent access from          │ │
│ │                              │            │ JavaScript.                  │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is the sessionid cookie      │ 🟢 Success │ Sessionid cookie is marked   │ │
│ │ Secure?                      │            │ as Secure. It will only be   │ │
│ │                              │            │ sent over HTTPS.             │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Does the sessionid cookie    │ 🟢 Success │ Sessionid cookie is marked   │ │
│ │ have a SameSite flag?        │            │ as SameSite=Lax or           │ │
│ │                              │            │ SameSite=Strict. This helps  │ │
│ │                              │            │ prevent CSRF attacks.        │ │
│ ├──────────────────────────────┼────────────┼──────────────────────────────┤ │
│ │ Is the X-Frame-Options       │ 🟢 Success │ X-Frame-Options header is    │ │
│ │ header set?                  │            │ set to DENY or SAMEORIGIN.   │ │
│ │                              │            │ Your site is protected       │ │
│ │                              │            │ against clickjacking         │ │
│ │                              │            │ attacks.                     │ │
│ └──────────────────────────────┴────────────┴──────────────────────────────┘ │
╰──────────────────────────────────────────────────────────────────────────────╯
```

## Advanced Usage

If you are trying to scan a website that uses a self-signed SSL certificate, or has another SSL issue that you want to
ignore, you can pass the `--insecure` flag to the command. This tells the HTTP client to ignore SSL errors.

If you want to return the output in JSON format, you can pass the `--output-json` flag to the command. This will output a
JSON response in your terminal which can be copied/pasted or piped into a file or other tools.

## API

The `djcheckup` library can also be imported into your own code as a library so you can incorporate the results into
your own tools.

In the following basic example, `result` is a `SiteCheckResultDict` typed dictionary. See `outputs.py` for
implementation details:

```python
from djcheckup import run_checks

result = run_checks("https://djcheckup.com")

print(result["url"])

for check_result in result["check_results"]:
    print(check_result["name"])
    print(check_result["result"])
```

When using `djcheckup` programmatically, you can swap out the HTTP client with your own client with any specific
configuration you require. By default, DJ Checkup uses the [Requests](https://requests.readthedocs.io/) library. You can
create your own Requests session with custom configuration and pass it to the `run_checks` method.

You can also change the output to return a JSON string response. See `api.py` for implementation details.

A full example could look like the following, which uses a custom Requests session and returns JSON:

```python
import requests
from djcheckup import run_checks


client = requests.Session()
client.headers.update({"User-Agent": "My User Agent"})
client.verify = True

result = run_checks("https://djcheckup.com", client=client, output_format="json")

print(result)
```

[![Published on Django Packages](https://img.shields.io/badge/Published%20on-Django%20Packages-0c3c26)](https://djangopackages.org/packages/p/djcheckup/)
