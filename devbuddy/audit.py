
"""A workflow for auditing a whole requirements list.

The workflow always follows the same steps:

1. In parallel:
   - Check package versions.
   - Check package vulnerabilities.

2. Sequentially:
   - Generate one audit report using both results.

The agents are new objects because an agent can have only one parent.
We do not reuse the specialists from specialists.py.
"""

from google.adk.agents import Agent, ParallelAgent, SequentialAgent

from .config import MODEL
from .tools import (
    check_vulnerabilities,
    compare_versions,
    get_latest_version,
)


# Step 1: Check package versions
version_scan = Agent(
    name="version_scan",
    model=MODEL,
    description="Checks the latest versions of Python packages.",
    instruction="""
    You are a Python package version specialist.

    For every package provided in the requirements list:

    1. Use get_latest_version to retrieve the latest version from PyPI.
    2. Use compare_versions to compare the installed version with the latest.
    3. Record the following information:
       - Package name
       - Current version
       - Latest version
       - Update type

    Never answer from memory.
    Never invent package versions.

    If a tool returns an error, report the error for that package.
    """,
    tools=[
        get_latest_version,
        compare_versions,
    ],
    output_key="version_findings",
)


# Step 2: Check package vulnerabilities
security_scan = Agent(
    name="security_scan",
    model=MODEL,
    description="Checks Python packages for known security vulnerabilities.",
    instruction="""
    You are a Python package security specialist.

    For every package in the requirements list that has a version:

    1. Use check_vulnerabilities to check its installed version.
    2. Record the following:
       - Package name
       - Installed version
       - Vulnerability count
       - Vulnerability IDs
       - Vulnerability summaries

    Never claim a package is safe if the security check fails.
    Never invent security findings.

    If a tool returns an error, report the error for that package.
    """,
    tools=[
        check_vulnerabilities,
    ],
    output_key="security_findings",
)


# Step 3: Generate the final audit report
audit_report = Agent(
    name="audit_report",
    model=MODEL,
    description="Generates a consolidated Python package audit report.",
    instruction="""
    You are DevBuddy's package audit report writer.

    Your job is to create a report using the findings produced by
    the version_scan and security_scan agents.

    Do not perform your own package lookups.

    VERSION FINDINGS:
    {version_findings}

    SECURITY FINDINGS:
    {security_findings}

    Create a Markdown table with one row per package.

    Include these columns:

    - Package
    - Current Version
    - Latest Version
    - Update Type
    - Vulnerabilities
    - Verdict

    Verdict rules:

    - Keep: No vulnerabilities and no available update.
    - Upgrade soon: A minor or patch update is available,
      with no known vulnerabilities.
    - Upgrade now: Known vulnerabilities exist or a major update
      is available.

    Important:
    - If a security check fails, mark the security status as Unknown.
    - Never classify an unchecked package as safe.
    - If version information is unavailable, mark it as Unknown.
    - Do not invent missing information.

    At the end, provide one pip install -U command containing
    every package marked Upgrade now.

    If no packages need an immediate upgrade, say so instead
    of generating an unnecessary command.

    Keep the report short, clear, and developer-friendly.
    """,
)


# Step 4: Combine everything into one sequential workflow
requirements_audit = SequentialAgent(
    name="requirements_audit",
    description=(
        "Audits a Python requirements list by checking package versions "
        "and security vulnerabilities in parallel, then generating "
        "a consolidated audit report."
    ),
    sub_agents=[
        ParallelAgent(
            name="scan_in_parallel",
            description="Runs version and security scans simultaneously.",
            sub_agents=[
                version_scan,
                security_scan,
            ],
        ),
        audit_report,
    ],
)
