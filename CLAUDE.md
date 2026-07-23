# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A simple resume website built with Flask. Displays a public resume page and a password-protected admin panel for editing resume content. Data is stored as JSON — no database required.

## Commands

```bash
# Install deps
pip install -r requirements.txt

# Run dev server (debug mode, auto-reload)
python app.py

# The app runs on http://localhost:5000
```

## Architecture

- **`app.py`** — Single-file Flask app. All routes, auth logic, and JSON I/O live here.
  - `load_data()` uses `deep_merge()` to fill missing keys from `DEFAULT_DATA`, so the templates never break on incomplete JSON.
  - `save_data(data)` overwrites `data/resume.json` with whatever is POSTed — no validation beyond JSON parse.
  - `login_required` decorator checks `session['logged_in']`.
  - Admin password defaults to `admin123`, overridable via `ADMIN_PASSWORD` env var. Secret key via `SECRET_KEY`.

- **`data/resume.json`** — Single source of truth for all resume content. Structure: `personal_info`, `education[]`, `work_experience[]`, `skills[]`, `projects[]`, `languages[]`, `certifications[]`.

- **Templates** — Jinja2, under `templates/`:
  - `base.html` — `<head>` skeleton with CSS link and `{% block content %}`.
  - `index.html` — Public resume: sidebar (profile, contact, skills, languages, certs) + main area (summary, work, education, projects). All sections guarded by `{% if %}`.
  - `admin.html` — Full form editor. Passes `resume` data as `INITIAL_DATA` JS global, then `admin.js` drives dynamic array add/remove and AJAX save to `/admin/save`.
  - `login.html` — Simple password form.

- **Static assets**:
  - `static/css/style.css` — CSS custom properties under `:root` for colors/spacing. Resume layout is flexbox sidebar+main. Print styles via `@media print`. Admin form uses CSS grid.
  - `static/js/admin.js` — Defines item templates (`WORK_EXPERIENCE_TEMPLATE`, etc.), field label mappings, and functions for rendering array items, collecting form data via `data-path`/`data-array-*` attributes, and async save.

## Routes

| Route | Methods | Auth | Purpose |
|-------|---------|------|---------|
| `/` | GET | No | Public resume display |
| `/admin/login` | GET, POST | No | Admin login form |
| `/admin/logout` | GET | No | Clear session, redirect to login |
| `/admin` | GET | Yes | Admin editor page |
| `/admin/save` | POST | Yes | Receive JSON, write to `data/resume.json` |
| `/admin/export` | GET | Yes | Return resume data as JSON |

## Key Design Decisions

- No database — JSON file is simple to edit manually and trivial to back up.
- `deep_merge` on load means the app survives corrupted or partial data gracefully.
- Admin save is a full overwrite; the JS collects the entire form into one JSON object and POSTs it.
- Array items (education, work, etc.) have template objects in `admin.js` — to add a new field to an array item, update the template, the field labels map, and the corresponding section in `index.html`.
