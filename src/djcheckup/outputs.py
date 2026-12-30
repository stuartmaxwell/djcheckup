"""Output formats for the site check results."""

import json
from collections.abc import Mapping, Sequence
from dataclasses import asdict
from enum import Enum
from typing import Any, TypedDict

from djcheckup.checks import SiteCheckResult


class CheckResponseDict(TypedDict):
    """Represents the response for a single check."""

    check_id: str
    name: str
    result: str  # from CheckResult
    severity_score: int  # from SeverityWeight
    message: str


class SiteCheckResultDict(TypedDict):
    """Represents the response for a site check."""

    url: str
    check_results: list[CheckResponseDict]


def normalize_for_json(obj: Any) -> Any:
    """Recursively convert a dict with Enums to a json-serialisable dict.

    This is used to convert the SiteCheckResult object to one that can be converted directly to JSON.

    Using `Any` as the type annotation is intentional to simplify the code.
    """
    # dict-like objects
    if isinstance(obj, Mapping):
        return {k: normalize_for_json(v) for k, v in obj.items()}

    # list-like objects
    if isinstance(obj, Sequence) and not isinstance(obj, (str, bytes, bytearray)):
        return [normalize_for_json(v) for v in obj]

    # Enums, e.g. SeverityWeight and CheckResult
    if isinstance(obj, Enum):
        return obj.value

    if isinstance(obj, (str, int)):
        return obj

    # The following code should never be reached
    msg = f"Unexpected type: {type(obj)}"  # pragma: no cover
    raise TypeError(msg)  # pragma: no cover


def sitecheck_as_dict(site_result: SiteCheckResult) -> SiteCheckResultDict:
    """Convert SiteCheckResult into JSON-serialisable dict."""
    return normalize_for_json(asdict(site_result))


def sitecheck_as_json(site_result: SiteCheckResult) -> str:
    """Convert SiteCheckResult into JSON string."""
    data = sitecheck_as_dict(site_result)
    return json.dumps(data)
