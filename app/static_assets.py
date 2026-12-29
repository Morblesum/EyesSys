"""Isolated Streamlit assets for the packaged application."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def extract_assets(archive):
    """Return the owner of a fully extracted directory, or clean up on error."""
    folder = TemporaryDirectory(prefix="topcon-streamlit-")
    try:
        with ZipFile(archive) as bundle:
            bundle.extractall(folder.name)
        index = Path(folder.name) / "index.html"
        if not index.is_file() or not index.stat().st_size:
            raise ValueError("Streamlit 静态资源缺少有效的 index.html")
        return folder
    except BaseException:
        folder.cleanup()
        raise
