# 🌡️ TempConv: Temperature Converter (Frontend + Backend)

Convert between Celsius, Fahrenheit and Kelvin. Enter a value and its original unit; the app shows the other two.

- **Backend:** Python standard library only (`http.server`), JSON REST API
- **Frontend:** plain HTML/CSS/JS, responsive, light/dark mode, keyboard accessible
- **No installs, no dependencies.** Needs Python 3.9+.

## Run in VS Code
1. **File → Open Folder…** and choose this folder.
2. Press **F5** (pick *Run TempConv server*), or in the terminal run:
   ```bash
   python -m backend.server        # macOS/Linux: python3
   ```
3. Open **http://127.0.0.1:8000**

Change port: `PORT=9000 python -m backend.server` (PowerShell: `$env:PORT=9000; python -m backend.server`).

## Run tests
```bash
python -m unittest discover -s tests -v -t .
```

## API
`POST /api/convert`
```json
{ "value": 25, "unit": "C" }
```
→ `200`
```json
{ "input": { "value": 25.0, "unit": "C" }, "results": { "F": 77.0, "K": 298.15 } }
```
Bad input → `400 {"error": "..."}` (non-numeric value, unknown unit, below absolute zero).
`GET /api/health` → `{"status": "ok"}`

## Structure
```
backend/    converter.py (logic) · server.py (API + static files)
frontend/   index.html · style.css · app.js
tests/      test_app.py
.vscode/    F5 launch + test settings
.github/    CI workflow
```

## Push to GitHub
```bash
git init
git add .
git commit -m "Temperature converter: frontend + backend"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/tempconv-app.git
git push -u origin main
```
CI (Actions tab) runs the tests on Python 3.9–3.12 on every push.

## Deploy publicly
GitHub Pages hosts static files only, so it can't run this Python backend. Use a Python host
(Render, Railway, Fly.io) with start command `python -m backend.server` and env `HOST=0.0.0.0`.
