# Security policy

## Supported versions

Security and privacy fixes are provided for the latest version on the `main` branch. Older versions are kept as tags for history only.

## Reporting a vulnerability

Please do **not** open a public issue for security or privacy problems.

Use GitHub private vulnerability reporting in this repository (**Security → Advisories → Report a vulnerability**), or contact the
maintainer [@sunpole](https://github.com/sunpole) privately. Include:

- affected cdrDSave version or commit, Windows version, Python version, and CorelDRAW version;
- steps to reproduce and potential impact (for example: unexpected network access, writing outside the chosen output/temporary folder,
  reading unrelated local files, modifying the source CDR, or persisting sensitive document contents);
- any suggested fix.

Never include real CDR files containing confidential artwork, customer data or personal paths, and never include tokens, passwords or
other secrets. The maintainer aims to acknowledge reports within 7 days and to publish a fix and advisory once an issue is confirmed.

## Surface (0.1.0)

- cdrDSave is a local Windows desktop utility plus CLI. It does **not** make network calls or send telemetry.
- The engine reads the selected CDR as a ZIP container, creates a temporary copy inside the system temporary directory with version
  markers substituted for CorelDRAW 25, and invokes PowerShell to open that copy in the locally installed, licensed CorelDRAW 25 via COM.
  The output is saved by CorelDRAW's own Save As to the chosen path and reopened for verification.
- The source CDR is never modified. CLI refuses to write over the source; GUI rejects the same path. Existing output files require
  explicit confirmation (GUI) or `--force` (CLI).
- History in `%APPDATA%\cdrdsave\settings.json` stores only file paths of recently opened documents and the last target version.
  The journal window shows technical steps and paths, never the contents of the document. "Очистить историю" removes the history list
  after confirmation. No secrets or document contents are written to logs or settings.
- The version-marker substitution bypasses CorelDRAW's "file is newer than the application" check. It is not a security boundary and
  does not sandbox the document: CorelDRAW processes the file as usual (including any CorelDRAW security prompts for macros or content).
  Only open CDR files from sources you trust.
- Out of scope: CorelDRAW or Windows vulnerabilities themselves, documents produced by untrusted third parties, and loss of formatting
  or features that do not work in CorelDRAW 25 (that is a documented compatibility limitation, not a security defect).
