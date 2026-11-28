
"""Tools for the devbuddy agent.

Each tool is a plain Python function. ADK reads the name, type hints,
and docstring to show the model when and how to use it.

Both web APIs used here are free and require no API key.
"""

import json
import re
import urllib.error
import urllib.request


def _get_json(url: str, payload: dict | None = None) -> dict:
    """Send a GET request or POST when a payload is provided."""
    data = json.dumps(payload).encode("utf-8") if payload is not None else None

    request = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "devbuddy-workshop",
        },
        method="POST" if data is not None else "GET",
    )

    with urllib.request.urlopen(request, timeout=10) as response:
        return json.load(response)


def get_latest_version(package_name: str) -> dict:
    """Get the latest released version of a Python package from PyPI.

    Use this whenever the user asks about a package's version or
    whether an update exists. Never answer from memory.

    Args:
        package_name: The package name on PyPI, e.g. "requests".

    Returns:
        A dictionary containing the latest version and package information,
        or an error message.
    """
    try:
        info = _get_json(
            f"https://pypi.org/pypi/{package_name.strip()}/json"
        )["info"]

    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {
                "status": "error",
                "error_message": f"Package {package_name} is not on PyPI.",
            }

        return {
            "status": "error",
            "error_message": f"PyPI returned HTTP {exc.code}.",
        }

    except Exception as exc:
        return {
            "status": "error",
            "error_message": f"Could not reach PyPI: {exc}",
        }

    return {
        "status": "success",
        "package": info["name"],
        "latest_version": info["version"],
        "summary": info["summary"],
        "requires_python": info["requires_python"],
    }


def check_vulnerabilities(package: str, version: str) -> dict:
    """Check a Python package version for known security vulnerabilities.

    Uses OSV.dev, Google's Open Source Vulnerabilities database.

    Use this when the user asks if a version is safe or before
    recommending a version to keep.

    Args:
        package: The package name on PyPI, e.g. "requests".
        version: The version to check, e.g. "2.25.0".

    Returns:
        A dictionary containing the number of known vulnerabilities
        and up to five vulnerability details, or an error message.
    """
    try:
        results = _get_json(
            "https://api.osv.dev/v1/query",
            payload={
                "package": {
                    "name": package.strip(),
                    "ecosystem": "PyPI",
                },
                "version": version.strip(),
            },
        )

    except Exception as exc:
        return {
            "status": "error",
            "error_message": f"Could not reach OSV.dev: {exc}",
        }

    vulns = results.get("vulns", [])

    return {
        "status": "success",
        "package": package,
        "version": version,
        "vulnerability_count": len(vulns),
        "vulnerabilities": [
            {
                "id": vulnerability["id"],
                "summary": vulnerability.get(
                    "summary", "No summary"
                ),
            }
            for vulnerability in vulns[:5]
        ],
    }


def compare_versions(current: str, latest: str) -> dict:
    """Compare two version numbers and identify the update type.

    Use this whenever you need to determine if a version is outdated.

    Example: 1.10.0 is newer than 1.9.0.

    Args:
        current: Installed version, e.g. "2.9.0".
        latest: Latest version, e.g. "2.10.1".

    Returns:
        A dictionary containing the comparison result:
        major, minor, patch, same, or unknown.
    """

    def parse_version(version: str) -> tuple[int, int, int] | None:
        parts = re.findall(r"\d+", version)[:3]

        if not parts:
            return None

        parts += ["0"] * (3 - len(parts))

        return tuple(int(part) for part in parts)

    cur = parse_version(current)
    new = parse_version(latest)

    if cur is None or new is None:
        return {
            "status": "error",
            "error_message": "Version must look like 1.2.3.",
        }

    if cur >= new:
        update_type = "same"
    elif cur[0] < new[0]:
        update_type = "major"
    elif cur[1] < new[1]:
        update_type = "minor"
    else:
        update_type = "patch"

    return {
        "status": "success",
        "current": current,
        "latest": latest,
        "is_outdated": cur < new,
        "update_type": update_type,
    }
