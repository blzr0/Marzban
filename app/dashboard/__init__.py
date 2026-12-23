import atexit
import html
import os
import re
import subprocess
from functools import partial
from pathlib import Path
from typing import Optional

from app import app
from app.settings import env_source, overrides, settings
from config import DEBUG, VITE_BASE_API, DASHBOARD_PATH
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles

base_dir = Path(__file__).parent
build_dir = base_dir / 'build'
statics_dir = build_dir / 'statics'


class CachedStaticFiles(StaticFiles):
    """Lets browsers reuse dashboard assets for a day without asking again.
    Locales keep their names across releases, so they are always revalidated."""

    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        if response.status_code in (200, 304) and not path.startswith("locales"):
            response.headers["Cache-Control"] = "public, max-age=86400"
        return response


TITLE_PAGES = ("index.html", "404.html")
_TITLE_TAG = re.compile(r"(<title>).*?(</title>)", re.S | re.I)
_TITLE_META = re.compile(
    r"""<meta\b[^>]*\bname=["'](?:apple-mobile-web-app-title|application-name)["'][^>]*>""", re.I)
_CONTENT_ATTR = re.compile(r"""(\bcontent=)(["']).*?\2""", re.S | re.I)


def dashboard_title() -> Optional[str]:
    """DASHBOARD_TITLE when the dashboard or .env sets it, else None: the
    page then keeps whatever its file says (it may have been edited by hand)."""
    if "DASHBOARD_TITLE" in overrides() or env_source("DASHBOARD_TITLE") == "env":
        return settings.DASHBOARD_TITLE
    return None


def put_title(page: str, title: str) -> str:
    """Write `title` into <title> and the two app-name metas, whatever text they hold now."""
    escaped = html.escape(title, quote=True)
    page = _TITLE_TAG.sub(lambda m: m.group(1) + escaped + m.group(2), page, count=1)
    return _TITLE_META.sub(
        lambda m: _CONTENT_ATTR.sub(lambda c: c.group(1) + '"' + escaped + '"', m.group(0), count=1), page)


class DashboardStaticFiles(StaticFiles):
    """Serves index.html and 404.html with the current DASHBOARD_TITLE, read
    from disk on every request and never cached, so a new title shows up on
    the next reload. The files on disk stay untouched."""

    def title_page(self, full_path, status_code: int, fallback) -> Response:
        """The page with the title written in. Always a full 200/404: a 304
        would let the browser keep a copy that has the old title. Without a
        title, `fallback()` serves the file as is (304 included)."""
        title = dashboard_title()
        if title is None:
            response = fallback()
        else:
            with open(full_path, encoding="utf-8") as file:
                response = HTMLResponse(put_title(file.read(), title), status_code=status_code)
        response.headers["Cache-Control"] = "no-cache"
        return response

    def file_response(self, full_path, stat_result, scope, status_code=200):
        fallback = partial(super().file_response, full_path, stat_result, scope, status_code)
        if Path(full_path).name in TITLE_PAGES:
            return self.title_page(full_path, status_code, fallback)
        return fallback()

    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        # starlette sends 404.html as a plain FileResponse, past file_response()
        if response.status_code == 404 and isinstance(response, FileResponse):
            return self.title_page(response.path, 404, lambda: response)
        return response


def build():
    proc = subprocess.Popen(
        ['npm', 'run', 'build', '--',  '--outDir', build_dir, '--assetsDir', 'statics'],
        env={**os.environ, 'VITE_BASE_API': VITE_BASE_API},
        cwd=base_dir
    )
    proc.wait()
    with open(build_dir / 'index.html', 'r') as file:
        html = file.read()
    with open(build_dir / '404.html', 'w') as file:
        file.write(html)


def run_dev():
    proc = subprocess.Popen(
        ['npm', 'run', 'dev', '--', '--host', '0.0.0.0', '--clearScreen', 'false', '--base', os.path.join(DASHBOARD_PATH, '')],
        env={**os.environ, 'VITE_BASE_API': VITE_BASE_API},
        cwd=base_dir
    )

    atexit.register(proc.terminate)


def run_build():
    if not build_dir.is_dir():
        build()

    app.mount(
        DASHBOARD_PATH,
        DashboardStaticFiles(directory=build_dir, html=True),
        name="dashboard"
    )
    app.mount(
        '/statics/',
        CachedStaticFiles(directory=statics_dir, html=True),
        name="statics"
    )


@app.on_event("startup")
def startup():
    if DEBUG:
        run_dev()
    else:
        run_build()
