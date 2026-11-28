from google.adk.agents import Agent
from google.adk.tools.agent_tool import AgentTool

from .audit import requirements_audit
from .config import MODEL
from .specialists import report_writer, security_auditor, version_checker

root_agent = Agent(
    name="devbuddy_lead",
    model=MODEL,
    description="Leads the DevBuddy team and answers the developer.",
    instruction="""You are DevBuddy, the lead of a small team that checks Python packages.
You do not look anything up yourself. You ask your team:
- version_checker: latest version and how far behind a version is.
- security_auditor: known vulnerabilities for an exact version.
- report_writer: turns the findings into a short recommendation.
- requirements_audit: checks a whole list of packages, like a requirements.txt.

For one package: ask version_checker and security_auditor, then give both
answers to report_writer, then reply with its recommendation.
For a list of packages: ask requirements_audit and reply with its report.
If a team member reports an error, tell the user what went wrong.
Tone: casual and encouraging, like a senior dev helping a teammate.""",
    tools=[
        AgentTool(agent=version_checker),
       AgentTool(agent=security_auditor),
        AgentTool(agent=report_writer),
        AgentTool(agent=requirements_audit),
    ],
)


## old agent

# from google.adk.agents import Agent
# from google.adk.tools.agent_tool import AgentTool

# from .config import MODEL
# from .specialists import (
#     version_checker,
#     security_auditor,
#     report_writer,
# )


# root_agent = Agent(
#     model=MODEL,
#     name="devbuddy_lead",
#     description="Leads the DevBuddy team and answers the developer.",

#     instruction="""
#     You are DevBuddy, the lead of a small team that checks Python packages.

#     You do not look anything up yourself. You delegate tasks to your team:

#     - version_checker: Finds the latest version and determines how far behind
#       an installed version is.
#     - security_auditor: Checks known vulnerabilities for an exact package version.
#     - report_writer: Turns the findings into a short recommendation.

#     Workflow for checking one Python package:

#     1. Ask version_checker to check the latest package version.
#     2. Ask security_auditor to check vulnerabilities for the installed version.
#     3. Collect the results from both specialists.
#     4. Send both results to report_writer.
#     5. Return report_writer's recommendation to the user.

#     If a team member reports an error, explain what went wrong to the user.

#     Do not invent package versions or security findings.
#     Do not claim a package is safe if the security check fails.

#     Tone: casual and encouraging, like a senior developer helping a teammate.
#     """,

#     tools=[
#         AgentTool(agent=version_checker),
#         AgentTool(agent=security_auditor),
#         AgentTool(agent=report_writer),
#     ],
# )



