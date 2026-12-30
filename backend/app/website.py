"""Serve the built website from the backend, so there is only one app to put online."""

from pathlib import Path

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles


def add_website(app, folder):
    folder = Path(folder)
    app.mount("/assets", StaticFiles(directory=folder / "assets"))

    @app.get("/favicon.svg", include_in_schema=False)
    def icon():
        return FileResponse(folder / "favicon.svg")

    # The same page serves "/" and "/abc123". It reads the address and picks the right screen.
    @app.get("/", include_in_schema=False)
    @app.get("/{code}", include_in_schema=False)
    def page(code: str = ""):
        # no-cache: always check for a newer version. DENY: nobody can hide our page inside theirs.
        headers = {"Cache-Control": "no-cache", "X-Frame-Options": "DENY"}
        return FileResponse(folder / "index.html", headers=headers)
