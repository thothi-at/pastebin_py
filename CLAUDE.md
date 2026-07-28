# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

`pastebin_py` is a minimal single-file pastebin web app built with FastAPI. Everything —
routes, HTML templating, and storage — lives in `main.py`. There is no database, no
templates directory, no static assets directory, and no test suite.

## Development commands

The project uses `uv` for dependency management (see `uv.lock`).

- Install dependencies: `uv sync`
- Run the dev server: `uv run uvicorn main:app --reload` (or `uv run main.py`, which
  starts uvicorn on `127.0.0.1:8080` without reload)
- Run a one-off command in the project's env: `uv run <command>`

There is no lint, format, or test tooling configured in this repo (no pytest, ruff,
black, etc. in `pyproject.toml`).

## Architecture

- **`main.py`** is the entire application:
  - `pastes`: a process-local, in-memory `list[str]` acting as the datastore. It is
    reset every time the process restarts (no persistence).
  - `MAX_PASTES = 3`: the store is capped as a ring buffer — `create()` appends and
    then pops from the front (`pastes.pop(0)`) once the list exceeds this size.
  - `TEMPLATE`: the entire page (HTML/CSS/JS) is one Python string rendered via
    `str.format()`. Because of this, literal `{`/`}` in the CSS/JS must be escaped as
    `{{`/`}}` — keep this in mind when editing the template.
  - `render(pastes, request)`: builds the `<details>` list (newest first, via
    `reversed(pastes)`) and fills in the `TEMPLATE`. Each paste is shown as a
    collapsible summary (first 25 chars) with a "copy to clipboard" button, and the
    full content in a readonly `<textarea>`.
  - Two routes: `GET /` (`index`, renders the form + current pastes) and
    `POST /` (`create`, appends a new paste from the `content` form field, then
    re-renders the same page).
  - Styling comes from the Pico CSS CDN and Google's Material Icons font, both loaded
    via `<link>` tags in the template — there's no local CSS/JS build step.

## Known issue

`render()` calls `request.url_for("pastebin")` to build the form's `action` URL, but
the `POST /` route is registered with `name="/pastebin"` (leading slash) while the
`GET /` route is named `index`. Since no route is named exactly `"pastebin"`, this
currently raises `starlette.routing.NoMatchFound` and `GET /` returns a 500 on every
request. Any work in this repo will likely need this route-name mismatch resolved
before the app is otherwise testable end-to-end.
