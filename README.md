# Docker Image Fetcher 🐳

Reads a list of GitHub repos from a CSV file, fetches `values.yaml`
from each repo, extracts the docker image, and saves results to output CSV.

## Setup

### 1. Clone this repo
git clone https://github.com/BuddhiniEkanayake/docker-image-fetcher.git
cd docker-image-fetcher

### 2. Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

### 3. Install dependencies
pip install -r requirements.txt

### 4. Create your .env file
Create a `.env` file in the root folder:
GITHUB_TOKEN=your_github_personal_access_token
GITHUB_ORG=your_github_username

### 5. Prepare repos.csv
repo_slug,team_name
service-alpha,team-alpha
service-beta,team-beta

### 6. Run
python fetch_images.py

## Output
output.csv will be created with repo_slug, team_name, docker_image columns.