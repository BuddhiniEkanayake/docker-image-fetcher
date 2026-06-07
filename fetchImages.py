import os
import base64
import pandas as pd
import requests
import yaml
from dotenv import load_dotenv

# ─── Load secrets from .env ───────────────────────────────────────────────────
load_dotenv()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_ORG   = os.getenv("GITHUB_ORG")

# ─── CONFIG ───────────────────────────────────────────────────────────────────
INPUT_FILE  = "repos.csv"
OUTPUT_FILE = "output.csv"
YAML_PATH   = "helm/{repo}/values.yaml"
# ─────────────────────────────────────────────────────────────────────────────

HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json"
}

# ─────────────────────────────────────────────────────────────────────────────
def fetch_yaml(repo_slug):
    """Fetch and parse values.yaml from GitHub repo."""
    path     = YAML_PATH.format(repo=repo_slug)
    url      = f"https://api.github.com/repos/{GITHUB_ORG}/{repo_slug}/contents/{path}"
    response = requests.get(url, headers=HEADERS)

    if response.status_code == 200:
        content = response.json().get("content", "")
        decoded = base64.b64decode(content).decode("utf-8")
        return yaml.safe_load(decoded)

    elif response.status_code == 401:
        print(f"  [ERROR] Invalid GitHub token — check your .env file")
        return None

    elif response.status_code == 404:
        print(f"  [WARN]  File not found in '{repo_slug}' → {path}")
        return None

    else:
        print(f"  [WARN]  Unexpected error for '{repo_slug}' → HTTP {response.status_code}")
        return None

# ─────────────────────────────────────────────────────────────────────────────
def extract_image(yaml_data):
    """Extract docker image string from parsed YAML."""
    if not yaml_data:
        return "ERROR - could not fetch file"

    image = yaml_data.get("image")

    if isinstance(image, str):
        # Format → image: myorg/myapp:1.0.0
        return image

    elif isinstance(image, dict):
        # Format → image: {repository: ..., tag: ...}
        repo = image.get("repository", "")
        tag  = image.get("tag", "latest")
        return f"{repo}:{tag}"

    return "ERROR - unknown yaml format"

# ─────────────────────────────────────────────────────────────────────────────
def main():

    # ── Validate token loaded ────────────────────────────────────────────────
    if not GITHUB_TOKEN or not GITHUB_ORG:
        print(" ERROR: GITHUB_TOKEN or GITHUB_ORG missing in .env file!")
        return

    # ── Load input CSV ───────────────────────────────────────────────────────
    print(f"\n Loading '{INPUT_FILE}'...")
    try:
        df = pd.read_csv(INPUT_FILE)
    except FileNotFoundError:
        print(f" ERROR: '{INPUT_FILE}' not found!")
        print(f"   Make sure repos.csv is in the same folder as this script.")
        return

    print(f"    Found {len(df)} repos\n")
    print("-" * 50)

    # ── Loop through each repo ───────────────────────────────────────────────
    docker_images = []

    for index, row in df.iterrows():
        repo_slug = row["repo_slug"]
        team_name = row["team_name"]

        print(f" [{index + 1}/{len(df)}] {repo_slug}  ({team_name})")

        yaml_data    = fetch_yaml(repo_slug)
        docker_image = extract_image(yaml_data)
        docker_images.append(docker_image)

        print(f"    Docker Image: {docker_image}\n")

    # ── Add docker_image column ──────────────────────────────────────────────
    df["docker_image"] = docker_images

    # ── Save to CSV ──────────────────────────────────────────────────────────
    df.to_csv(OUTPUT_FILE, index=False)

    # ── Print summary ────────────────────────────────────────────────────────
    print("-" * 50)
    print(f"\n Done! Output saved to '{OUTPUT_FILE}'")
    print(f"    Full path : {os.path.abspath(OUTPUT_FILE)}")
    print(f"   Total repos  : {len(df)}")
    print(f"    Successful : {sum(1 for i in docker_images if 'ERROR' not in i)}")
    print(f"    Errors     : {sum(1 for i in docker_images if 'ERROR' in i)}\n")

    # ── Print table preview ──────────────────────────────────────────────────
    print(" Preview of output.csv:")
    print("-" * 50)
    print(df.to_string(index=False))
    print("-" * 50)

# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()
