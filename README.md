![DocTrail — Offline Markdown link checker](assets/banner.svg)

**Catch broken links before readers do.** DocTrail checks local links, images and heading anchors across a repository. It compares filenames letter by letter, even on Windows.

[Quick start](#quick-start) · [Reading a report](#reading-a-report) · [Automation](#automation) · [MIT license](LICENSE)

## See it in action

A README points to `Logo.png`. The file on disk is named `logo.png`. Both names may work on your laptop, but a case-sensitive server only accepts one.

```console
$ python doctrail.py demo
README.md:1 [case] Logo.png -> logo.png
1 documents, 1 local links, 1 issues
```

Change the Markdown link and run the check again. DocTrail leaves your files untouched.

## Quick start

### Windows x64

[Download DocTrail 1.0 for Windows](https://github.com/e42712236-ux/DocTrail/releases/tag/v1.0.0) and run the setup executable. No separate Python installation is needed. The installer is unsigned. Compare the SHA-256 hash with the release notes before running it.

Launch **DocTrail** from Start for English or **DocTrail (RU)** for Russian. Choose the root folder of your project, review the findings and select **Save JSON** to export a report. Uninstall through Windows Settings.

### Run from source

Use Python 3.12 or newer. From the extracted project directory, create a virtual environment and activate it.

| Platform | Create | Activate |
| --- | --- | --- |
| Windows PowerShell | `py -m venv .venv` | `.\.venv\Scripts\Activate.ps1` |
| macOS / Linux | `python3 -m venv .venv` | `source .venv/bin/activate` |

```sh
python -m pip install -r requirements.txt
python doctrail.py .
```

**Check another project** with `python doctrail.py "../my-project"`. Choose the repository root so paths starting with a slash resolve correctly.

**Prefer a window?** Run `python gui.py` with Tkinter installed. English is the default. Run `python gui.py --ru` for Russian.

## Reading a report

| Finding | What to check |
| --- | --- |
| `case` | Match the spelling and capitalization on disk. |
| `missing` | Look for a moved file or renamed directory. |
| `anchor` | Compare the fragment with the current heading. |
| `outside` | Check whether the path climbs above the selected root. |
| `symlink` | Inspect the symbolic link manually. DocTrail skips it. |
| `read` | Check file permissions and UTF-8 encoding. |

A suggestion identifies one path component or heading slug. Review it before editing.

## Automation

```sh
python doctrail.py . --json > report.json
```

The report contains `files`, `links` and an `issues` array. Each finding includes `file`, `line`, `target`, `code` and `hint`. Reports may contain private filenames.

| Exit code | Meaning |
| --- | --- |
| 0 | Scan completed without findings |
| 1 | At least one finding |
| 2 | Invalid arguments or directory access error |

The included [GitHub Actions workflow](.github/workflows/check.yml) runs the tests and scans this repository on pushes and pull requests.

## Coverage and limits

- Reads UTF-8 `.md` and `.markdown` files with markdown-it-py. Supports tables, reference links, percent-encoded paths and duplicate headings.
- Scans run offline. External URLs, raw HTML attributes, code examples and unresolved reference definitions are skipped.
- Heading IDs approximate GitHub behavior. Custom HTML anchors, complex formatting and multiline links can affect results or line numbers.
- Use trusted local folders. Common dependency directories and symbolic links are skipped during discovery.

## Build the Windows installer

Use a Windows x64 virtual environment with the project requirements installed, plus Inno Setup 7 with ISCC on PATH.

    python -m pip install pyinstaller==6.22.3
    python -m PyInstaller --onedir --windowed --name DocTrail --copy-metadata markdown-it-py --copy-metadata mdurl gui.py
    ISCC setup.iss

## Contributing

Run `python -m unittest -v` before submitting changes. For a bug report, include a small Markdown sample, the directory layout and the expected finding. Remove private paths first.

Released under the [MIT license](LICENSE).
