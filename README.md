<p align="center">
  <img src="assets/header.svg" width="100%" alt="Pixel-art deep-space nebula in the style of James Webb telescope images: Tantely, data analyst, SQL, Power BI, Python">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-0d1422?style=flat-square&logo=python&logoColor=cfa06c" alt="Python"> <img src="https://img.shields.io/badge/SQL-0d1422?style=flat-square&logo=sqlite&logoColor=cfa06c" alt="SQL"> <img src="https://img.shields.io/badge/Power%20BI-0d1422?style=flat-square&logoColor=cfa06c" alt="Power BI"> <img src="https://img.shields.io/badge/FastAPI-0d1422?style=flat-square&logo=fastapi&logoColor=cfa06c" alt="FastAPI"> <img src="https://img.shields.io/badge/HTMX-0d1422?style=flat-square&logo=htmx&logoColor=cfa06c" alt="HTMX"> <img src="https://img.shields.io/badge/Claude%20Code-0d1422?style=flat-square&logo=claude&logoColor=cfa06c" alt="Claude Code">
</p>

<p align="center">
  <img src="assets/terminal.svg" width="100%" alt="Terminal: whoami, data analyst in Chilliwack, BC; now building job-app with Claude Code; next Docker and CI/CD">
</p>

## Tantely Rakotoarisoa

Data analyst (SQL, Power BI, Python) building software with an AI coding assistant. Based in Chilliwack, BC.

### Current project: job-app, a local job-search web app (Nov 2026 to now)

I build it with Claude Code as my AI coding assistant. I set the requirements, split the work into issues, and review and test the AI-generated code before it is merged. It is a personal project in progress, which I use for my own job search.

- **Collects postings** from job alert emails (Gmail API, OAuth 2.0) and from employer career boards, removes duplicates and stores them in SQLite.
- **Sorts job email** into proposals (confirmation, interview, rejection) that I accept or reject; nothing is written until I accept.
- **Builds tailored resumes and cover letters**: every claim is checked against one source-of-truth facts file, and the app asks me a question instead of guessing.
- **Tracks cost**: every model call is logged with tokens and dollars, with budgets that stop a run.

**Stack:** Python, FastAPI, Jinja2 and HTMX, SQLite, Gmail API with OAuth 2.0, Anthropic API, PowerShell, Git and GitHub.

**How I work on it:** each change starts as a GitHub issue with acceptance criteria, then a branch and a pull request that closes it. The automated tests run before every merge. As of Dec 4 2026: about 430 commits, 202 merged pull requests, 166 issues in 12 milestones, 51 test files.

**Security choices:** least-privilege Gmail scopes (the app can create drafts but never send or delete mail, and a test checks this), tokens and keys kept outside the repository, and the web app listens on localhost only.

The repository is private because it holds my personal data (job applications and email). I am happy to walk through the code and the issue history in an interview or a screen share.

**Learning next:** Docker and CI/CD with GitHub Actions.

<p align="center">
  <a href="https://www.linkedin.com/in/tantely-rakotoarisoa"><img src="https://img.shields.io/badge/LinkedIn-0d1422?style=flat-square&logo=linkedin&logoColor=9db6d2" alt="LinkedIn"></a>
</p>

<sub>Header and terminal are pixel art drawn by <code>scripts/gen_assets.py</code>: edit the text at the top and run <code>uv run scripts/gen_assets.py</code>.</sub>
