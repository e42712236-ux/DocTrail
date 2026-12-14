# DocTrail Check

Check local Markdown links, images and heading fragments from a terminal. Find filename case mistakes even on Windows. The scanner reads local files without modifying them or requesting external URLs.

Install the wheel with Python 3.12 or later and run these commands from a trusted project directory.

    doctrail-check .
    doctrail-check . --json

Exit codes are 0 for a clean scan, 1 for findings, and 2 for invalid arguments or directory access errors. Heading IDs approximate GitHub behavior. Raw HTML links and external URLs are skipped.

[Source, examples and limitations](https://github.com/e42712236-ux/DocTrail)
