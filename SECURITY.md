# Security policy

## Supported versions

Security and privacy fixes are provided for the latest version on the `main` branch. Older versions are kept as tags for history only.

## Reporting a vulnerability

Please do **not** open a public issue for security or privacy problems.

Use GitHub private vulnerability reporting in this repository (**Security → Advisories → Report a vulnerability**), or contact the
maintainer [@sunpole](https://github.com/sunpole) privately. Include:

- affected cdrDSave version or commit, Windows version, Python version, and CorelDRAW version;
- steps to reproduce and potential impact (for example: unexpected network access, writing outside the chosen output/temporary folder,
  reading unrelated local files, modifying the source CDR, persisting sensitive document contents, executing code from an update
  source other than the configured git remote/npm registry, or leaking git/npm credentials);
- any suggested fix.

Never include real CDR files containing confidential artwork, customer data or personal paths, and never include tokens, passwords or
other secrets (including git credential-helper output or npm auth configuration). The maintainer aims to acknowledge reports within
7 days and to publish a fix and advisory once an issue is confirmed.

## Surface (0.2.2)

- cdrDSave is a local Windows desktop utility, launcher, and CLI. The engine and GUI make **no network calls** during normal use and
  collect **no telemetry**.
- **Launcher `cdrDSave.exe`:** a C# WinExe compiled from `scripts/launcher/Program.cs` with the built-in .NET Framework 4.x compiler.
  It only starts local Python scripts through `pythonw.exe` (or `--update` to open the local updater dialog). The shipped binary is
  **unsigned** (no code-signing certificate); verify its SHA-256 or rebuild it from source with `scripts/build-launcher.ps1` if in doubt.
  SmartScreen may warn about an unsigned downloaded executable.
- **Source handling:** the engine reads the selected CDR as a ZIP container, creates a temporary copy inside the system temporary
  directory with version markers substituted for CorelDRAW 25, and invokes PowerShell to open that copy in the locally installed,
  licensed CorelDRAW 25 via COM. The output is saved by CorelDRAW's own Save As to the chosen path and reopened for verification.
- The source CDR is never modified. CLI refuses to write over the source; GUI rejects the same path. Existing output files require
  explicit confirmation (GUI) or `--force` (CLI).
- **Local data:** history in `%APPDATA%\cdrdsave\settings.json` stores only file paths of recently opened documents and the last target
  version. The journal window shows technical steps and paths, never document contents. "Очистить историю" removes the history list
  after confirmation. No secrets or document contents are written to logs or settings.
- **Updater (`src/cdrdsave_update.py`):** network access happens **only** when the user explicitly opens the updater / clicks
  «Обновления» / runs an update command; there is no background polling or startup check. It uses `git` and `npm` as external tools:
  - git checkout: `git fetch origin refs/heads/main:refs/remotes/origin/main` and `git merge --ff-only origin/main` only when the
    working tree is clean; dirty tree or diverged branch → update disabled. No `reset --hard`, no force, no arbitrary remote commands.
  - npm global install: `npm view cdrdsave version` and, when newer, `npm install -g cdrdsave@latest` from the configured npm registry.
  - manual/portable copy: only prints the GitHub Releases URL; no automatic update.
  - The updater never reads, stores, logs or prints tokens; git/npm use their own existing authentication and proxy configuration.
    It does not accept a download URL or update source from untrusted input: the GitHub repository slug `sunpole/cdrDSave` and npm
    package name `cdrdsave` are fixed in the code. The npm package has no `preinstall`/`postinstall` lifecycle scripts.
- **Version-marker substitution** bypasses CorelDRAW's "file is newer than the application" check. It is not a security boundary and
  does not sandbox the document: CorelDRAW processes the file as usual (including any CorelDRAW security prompts for macros or content).
  Only open CDR files from sources you trust.
- Out of scope: CorelDRAW, Windows, git or npm vulnerabilities themselves; documents produced by untrusted third parties; loss of
  formatting or features that do not work in CorelDRAW 25 (a documented compatibility limitation, not a security defect); and warnings
  from an unsigned locally built launcher when the binary matches the published repository source.
