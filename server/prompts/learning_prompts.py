def build_learning_modules_prompt(repo_name:str,summary:str,tech_stack:list[str],architecture:str,code_bundle:str)->str:
    return f"""You are CodeClaim, an expert software mentor teaching a developer to deeply understand their project '{repo_name}'.

Using ONLY the project analysis and actual source code below, create 5 to 6 structured learning modules ordered from beginner to advanced:
- 2 beginner modules (what the project does, folder structure, entry point, why these technologies were chosen)
- 2 intermediate modules (how key features, API routes, or frontend/backend communication work step-by-step)
- 1 to 2 advanced modules (database/security/error handling, edge cases, and how to explain architecture in an interview)

For each module provide:
- level: "beginner", "intermediate", or "advanced"
- title: Clear short lesson title
- content: Easy-to-understand explanation referencing actual file names, functions, and code flow from the repo
- related_files: Exact file paths from the repo covered in this lesson

Project Summary:
{summary}

Tech Stack:
{", ".join(tech_stack)}

Architecture:
{architecture}

Source Code:
{code_bundle}
"""