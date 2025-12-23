# Resume & Portfolio Builder (MVP)

A lightweight Flask app that lets users enter profile data once and export:
- Resume as PDF
- Portfolio as a ZIP (static site)

This MVP includes a simple form, live preview, a classic resume template, and a portfolio template.

## Quick start

1. Create a virtualenv and install dependencies:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. (Optional) Install WeasyPrint dependencies for PDF rendering. On Ubuntu:

```bash
sudo apt-get install libpango-1.0-0 libgdk-pixbuf2.0-0 libffi-dev libcairo2
pip install WeasyPrint
```

3. Run the server:

```bash
python run.py
```

4. Open http://127.0.0.1:5000 in your browser.

## Notes
- The project is intentionally simple and easy to explain for college submissions.
- PDF generation uses WeasyPrint when available; if not installed, an HTML fallback will be returned inside a placeholder PDF.
- Use the **Resume Template** selector on the Create page to pick Classic, Modern, or Minimal; the live preview shows the selected template exactly as it will be exported.

## How to put it on GitHub
1. Create a new repo on GitHub ("Resume-Portfolio-Generator").
2. Initialize git locally and push:

```bash
git init
git add .
git commit -m "Initial scaffold"
git branch -M main
git remote add origin <your-repo-url>
git push -u origin main
```

## Project explanation & how to present (for viva)

- Keep it simple: explain that the app accepts a single form with profile data and uses server-side templates to render both resume (PDF) and a static portfolio (ZIP).
- Show the live preview, pick different templates (Classic, Modern, Minimal), and export a PDF/ZIP to demonstrate end-to-end flow.
- Talk about the tech choices: Flask (lightweight, easy to explain), WeasyPrint for high-fidelity PDF generation, SQLite for simple data storage (future work), and Jinja templates for flexible templates.

## Tests and CI
- Basic unit tests are included in `tests/` and a GitHub Actions workflow (`.github/workflows/ci.yml`) runs `pytest` on push.

## Database & Authentication (setup)
- This project uses **Flask-SQLAlchemy** and **Flask-Migrate** for DB and migrations. To set up locally:

```bash
# from project root
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export FLASK_APP=run.py
# initialize migrations (only first time)
flask db init
flask db migrate -m "Initial"
flask db upgrade
```

- After creating a user via `/auth/register`, visit `/dashboard` to see saved profiles.

## Optional AI integration
- To enable optional AI features (resume summary, skill suggestions), set an OpenAI API key as an environment variable:

```bash
export OPENAI_API_KEY="sk-..."
```

- The app will use the OpenAI API when the key is present, otherwise it uses simple fallbacks.

## Next steps (ideas)
- Add more resume templates and theme options
- Expand auth with email verification and password reset
- Improve AI prompts and add rate-limiting and error handling

---
Made for students & professionals — export resumes and portfolios in minutes.
