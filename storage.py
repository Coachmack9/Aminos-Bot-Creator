"""Save each client's onboarding package in its own folder so client work never mixes."""
import io
import os
import re
import zipfile
from pathlib import Path

CLIENTS_DIR = Path(os.environ.get("CLIENTS_DIR", "clients"))


def slugify(name):
    """Lowercase, hyphen-separated, filesystem-safe client folder name."""
    slug = re.sub(r"[^a-z0-9]+", "-", (name or "").lower()).strip("-")
    return slug[:60]


def client_dir(name, root=None):
    """Return the client's folder path, guaranteed to sit directly inside the clients root."""
    slug = slugify(name)
    if not slug:
        raise ValueError("Client name is required")
    root = Path(root or CLIENTS_DIR).resolve()
    path = (root / slug).resolve()
    if path.parent != root:
        raise ValueError("Invalid client name")
    return path


def save_package(name, files, root=None):
    """Write {filename: text} into the client's folder and return the folder path."""
    path = client_dir(name, root)
    path.mkdir(parents=True, exist_ok=True)
    for filename, text in files.items():
        if "/" in filename or "\\" in filename or filename.startswith("."):
            raise ValueError(f"Invalid file name: {filename}")
        (path / filename).write_text(text, encoding="utf-8")
    return path


def zip_package(files):
    """Return the package as in-memory zip bytes for download."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for filename, text in files.items():
            zf.writestr(filename, text)
    return buf.getvalue()
