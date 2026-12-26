from urllib.parse import urlparse
import httpx
from server.exceptions.app_exception import AppException

IGNORED_DIRS = {
    "node_modules", ".git", ".venv", "venv", "dist", "build",
    "__pycache__", ".next", ".pytest_cache", "coverage",
}

IGNORED_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".webp",
    ".mp4", ".mp3", ".pdf", ".zip", ".lock", ".woff", ".woff2",
}

IGNORED_FILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml"}

def parse_github_url(github_url:str)-> tuple[str,str]:
    parsed=urlparse(github_url)

    if parsed.scheme!="https" or parsed.netloc.lower() != "github.com":
        raise AppException("Only public https://github.com/owner/repo URLs are allowed.")
    
    parts= [p for p in parsed.path.strip("/").split("/") if p]

    if len(parts)<2:
        raise AppException("Invalid GitHub repository URL. Expected https://github.com/owner/repo")
    
    owner = parts[0]
    repo=parts[1].removesuffix(".git")

    return owner,repo

def is_useful_file(path:str)->bool:
    parts = path.split("/")

    if any(part in IGNORED_DIRS for part in parts):
        return False
    
    filename= parts[-1]

    if filename in IGNORED_FILES:
        return False

    if any(filename.lower().endswith(ext) for ext in IGNORED_EXTENSIONS):
        return False
    
    return True

async def fetch_repo_files(owner:str, repo:str)->list[str]:

    async with httpx.AsyncClient(timeout=15.0) as client:
        repo_res = await client.get(f"https://api.github.com/repos/{owner}/{repo}")
        if repo_res.status_code==404:
            raise AppException("GitHub repository not found or is private.", status_code=404)
        
        if repo_res.status_code != 200:
            raise AppException("Failed to fetch repository info from GitHub.", status_code=502)

        default_branch = repo_res.json().get("default_branch", "main")

        tree_res=await client.get(f"https://api.github.com/repos/{owner}/{repo}/git/trees/{default_branch}?recursive=1")

        if tree_res.status_code != 200:
            raise AppException("Failed to fetch repository file tree.", status_code=502)
        
        tree = tree_res.json().get("tree", [])
        return [
            item["path"]
            for item in tree
            if item.get("type") == "blob" and is_useful_file(item["path"])
        ]

async def fetch_selected_files(owner:str,repo:str,file_paths: list[str],max_chars_per_file: int = 6000,)->dict[str,str]:
    contents:dict[str,str] = {}
    async with httpx.AsyncClient(timeout=15.0) as client:
        for path in file_paths[:10]:
            res=await client.get(f"https://api.github.com/repos/{owner}/{repo}/contents/{path}",
                headers={"Accept": "application/vnd.github.raw+json"},)
            if res.status_code==200:
                contents[path]=res.text[:max_chars_per_file]
    return contents
        



    