# Healthy Meal & Nutrition

## Setup

1. Create a Python virtual environment.
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies.
   ```powershell
   pip install -r requirements.txt
   ```

3. Run the app.
   ```powershell
   python main.py
   ```

4. Open http://localhost:5000 in your browser.

## Notes

- The JavaScript modules are now served from `static/`.
- `templates/index.html` uses Flask static URLs for the JS files.
- If Redis or Celery are unavailable, the app will still start, but background task support will be disabled.
