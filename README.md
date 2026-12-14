![DocTrail — Offline Markdown link checker](assets/banner.svg)

**Catch broken links before readers do.** DocTrail checks local links, images and heading anchors across a repository. It compares filenames letter by letter, even on Windows.

**[Download Windows x64 (.exe)](https://github.com/e42712236-ux/DocTrail/releases/download/v1.0.0/DocTrail-1.0.0-Windows-x64-Setup.exe)** · [Quick start](#quick-start) · [Reading a report](#reading-a-report) · [Automation](#automation) · [MIT license](LICENSE)

## See it in action

A link to `Logo.svg` can work on Windows even when the file is named `logo.svg`. On a case-sensitive server, the image disappears. Try this case and a broken heading link in a temporary folder. No changes are made to your project.

After [installing the Python dependency](#run-from-source), run the [demo](demo.py) from the project directory.

```console
$ python demo.py
README.md:1 [case] Logo.svg -> logo.svg
README.md:3 [anchor] #setp -> setup
After fixes: 0 issues
```

The demo corrects its own sample and checks it again. DocTrail itself only reports findings.

**Try it on your docs.** If a link works on GitHub but DocTrail flags it, [share a minimal example](https://github.com/e42712236-ux/DocTrail/issues/new) with your OS and the expected result. Please omit private paths.

## Quick start

### VS Code and CLI · 1.1

[Project site](https://e42712236-ux.github.io/DocTrail/) · [VSIX](https://e42712236-ux.github.io/DocTrail/downloads/doctrail-check-1.1.0.vsix) · [Python wheel](https://e42712236-ux.github.io/DocTrail/downloads/doctrail_check-1.1.0-py3-none-any.whl) · [SHA-256](https://e42712236-ux.github.io/DocTrail/downloads/SHA256SUMS.txt)

Download the VSIX or the Python wheel above. Both require Python 3.12+. The standalone Windows app below remains at 1.0.

- **VS Code** — choose **Extensions → … → Install from VSIX**, open a trusted local folder and run **DocTrail: Check Markdown Links**. See the [extension guide](extension/README.md).
- **Python** — from the download folder, run `python -m pip install doctrail_check-1.1.0-py3-none-any.whl`. Then run `doctrail-check .` inside your project. The unrelated PyPI package named `doctrail` is a different tool.

To build the extension from source, install the Python requirements, run `python build_extension.py`, enter the extension directory and run `npx @vscode/vsce package --no-dependencies`.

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

Save this as a workflow in your repository. The [composite action](action.yml) uses Linux and installs its pinned Markdown dependencies in a temporary directory. Scanning is offline. Set the optional directory to a subfolder if needed.

```yaml
name: Check documentation
on: [push, pull_request]
permissions:
  contents: read
jobs:
  links:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: e42712236-ux/DocTrail@v1.1.0
        with:
          directory: .
```

For machine-readable output from a source checkout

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
