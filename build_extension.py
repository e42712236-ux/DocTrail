"""Build the extension payload using dependencies installed in the current environment."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from importlib.metadata import distribution

root = Path(__file__).resolve().parent
with ZipFile(root / "extension/check.pyz", "w", ZIP_DEFLATED) as z:
    z.write(root / "doctrail_check.py", "__main__.py")
    for package in ("markdown-it-py", "mdurl"):
        dist = distribution(package)
        for file in dist.files:
            if ".." not in file.parts and (file.suffix == ".py" or "LICENSE" in file.name):
                z.write(dist.locate_file(file), file.as_posix())
