"""Run DocTrail on a disposable broken README, then check the repaired version."""
from pathlib import Path
from tempfile import TemporaryDirectory

from doctrail import scan


def main():
    with TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "logo.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")
        page = root / "README.md"
        page.write_text("![Logo](Logo.svg)\n# Setup\n[Install](#setp)", encoding="utf-8")
        for issue in scan(root)["issues"]:
            print("{file}:{line} [{code}] {target} -> {hint}".format(**issue))
        page.write_text("![Logo](logo.svg)\n# Setup\n[Install](#setup)", encoding="utf-8")
        print("After fixes:", len(scan(root)["issues"]), "issues")


if __name__ == "__main__":
    main()
