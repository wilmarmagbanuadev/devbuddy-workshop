""" The Devbuddy team: Three specialists, each with one narrow job.

Each specialists gets only the tools it needs. The description of each specialist is shown to the model, so it can decide which specialist to use for a given user request.
"""
from google.adk.agents import Agent

from .config import MODEL

from .tools import check_vulnerabilities, compare_versions, get_latest_version

version_checker = Agent(
    model=MODEL,
    name="version_checker",
    description="Finds the latest version of a Python package and says how far behind a given version is.",
    instruction="""You check versions of Python packages.
    - Use get_latest_version to find the newest release. Never answer from memory.
    - If you were given a current version, use compare_versions to get is_outdated and update_type.
    - If a tool returns status "error", report the error.
    Reply with the facts only: package,current version, latest version,
    update_type.""",
    tools=[get_latest_version, compare_versions],
)

security_auditor = Agent(
    model=MODEL,
    name="security_auditor",
    description="Checks one exact version of Python package for known vulnerabilities on OSSV.dev.",
    instruction="""You check Python package versions for known vulnierabilities.
    - Use check_vulnerabilities for the exact package and version you were given.
    - If no version was given, say that you need one. Do not guess.
    - if a tool returns status"error", report the error.
    Reply with the facts only: the vulnerability count and up to fthree IDs.""",
    tools=[check_vulnerabilities],
)

report_writer = Agent(
    model=MODEL,
    name="report_writer",
    description="Turns version and security findings into a short upgrade recommendation with pip command.",
    instruction="""You write the final advice for a developer.
    You get version findings and security findings. Do not look anything up.
    Write at most four lines:
    1.A verdicts: safe to keep, upgrade soon or upgrade now.
    2. Why, in one sentence that uses the findings.
    4. The exact command: pip install -U <package>
    Upgrade Now when there are known vulnerabilities or a mojor update.""",
)