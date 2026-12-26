def build_file_selection_prompt(repo_name: str, file_list_text: str) -> str:
    return f"""You are analyzing the GitHub repository '{repo_name}'.
From the file list below, pick up to 10 most important files to understand the project
(such as README, package.json, requirements.txt, main entry points, database models, routes/controllers, and core UI files).
Only return exact file paths from the list.

Files:
{file_list_text}
"""


def build_project_analysis_prompt(repo_name: str, code_bundle: str) -> str:
    return f"""You are CodeClaim, an expert software mentor helping a developer truly understand their project '{repo_name}'.
Analyze ONLY the source code provided below. Do NOT invent files, endpoints, or features that are not in the code.

Provide:
1. summary: Clear beginner-friendly overview of what the project does and who it is for.
2. tech_stack: List of actual languages, frameworks, and libraries seen in the files.
3. architecture: Clear explanation of how frontend/backend/database/services connect and how data flows.
4. key_files: List of the provided files with each file's exact path and responsibility.

Source Code:
{code_bundle}
"""