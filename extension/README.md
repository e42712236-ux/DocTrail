# DocTrail for VS Code

Install the VSIX via **Extensions → … → Install from VSIX**. Requires Python 3.12 or newer on PATH. The Markdown parser is bundled. You can set **doctrail.python** to the absolute path of your interpreter in user settings.

1. Open a trusted local folder and save your changes.
2. Run **DocTrail: Check Markdown Links** from the Command Palette.
3. Open **Problems** to jump to each finding. Run the command again after editing.

Checks saved Markdown files only. Each scan replaces previous DocTrail findings. External URLs are skipped. Heading IDs approximate GitHub behavior. No telemetry or online scanning.

[Source and limitations](https://github.com/e42712236-ux/DocTrail)
