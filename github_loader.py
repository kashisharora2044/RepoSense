import os
from urllib.parse import quote, urlparse

import requests

MAX_FILES = 100          # keeps indexing quick
MAX_FILE_SIZE = 100_000  # bytes; skips very large files


def parse_repo_url(url):
    """Turn https://github.com/owner/repo into ("owner", "repo")."""
    parsed = urlparse(url.strip())
    parts = [p for p in parsed.path.split("/") if p]
    if parsed.netloc not in ("github.com", "www.github.com") or len(parts) < 2:
        raise ValueError("Please use a valid URL")
    return parts[0], parts[1].removesuffix(".git")


def get(url, headers=None):
    """Make a GET request and turn common failures into clear messages."""
    try:
        response = requests.get(url, headers=headers, timeout=15)
    except requests.RequestException:
        raise ValueError("Could not reach GitHub. Check your internet connection.")

    if response.status_code == 404:
        raise ValueError("Repository not found. Is it public?")
    if response.status_code in (403, 429):
        raise ValueError("GitHub rate limit reached or access denied. Try again later.")
    if not response.ok:
        raise ValueError(f"GitHub error: {response.status_code}")
    return response


def fetch_python_files(url):
    """Return a list like [{"path": "app.py", "content": "..."}]."""
    owner, name = parse_repo_url(url)

    # A token is optional; it raises GitHub's request limit
    token = os.getenv("GITHUB_TOKEN")
    headers = {"Authorization": f"Bearer {token}"} if token else {}

    api = f"https://api.github.com/repos/{owner}/{name}"
    branch = get(api, headers).json()["default_branch"]
    tree = get(f"{api}/git/trees/{quote(branch, safe='')}?recursive=1", headers).json()

    paths = [
        item["path"]
        for item in tree["tree"]
        if item["type"] == "blob"
        and item["path"].endswith(".py")
        and item.get("size", 0) <= MAX_FILE_SIZE
    ]

    files = []
    for path in paths[:MAX_FILES]:
        raw_url = f"https://raw.githubusercontent.com/{owner}/{name}/{quote(branch)}/{quote(path)}"
        response = get(raw_url)
        files.append({"path": path, "content": response.content.decode("utf-8", errors="replace")})
    return files
