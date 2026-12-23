# Contributing to cdrDSave

Спасибо за интерес! / Thank you for your interest! Bug reports, tests, documentation fixes, and careful improvements are welcome.

cdrDSave is a local Windows utility: it repackages version markers in a temporary copy of a CorelDRAW CDR file and saves it to an older
CDR version through a locally installed **CorelDRAW 2024 (v25)** COM automation. It is developed with AI assistance - see [CREDITS.md](CREDITS.md).

## Ways to help

- **Bug reports:** use the bug report issue template. Include the cdrDSave version or commit, Windows version, Python version, Node/npm
  version (if the npm wrapper/updater was involved), CorelDRAW version, whether you used the GUI/exe/CLI, the source CDR version and target
  version, steps to reproduce, and the exact error text.
- **Test files:** attach only files you are allowed to share. **Never post private or confidential CDR files, customer artwork, fonts,
  personal paths, tokens, git/npm credentials, or screenshots with private data** in issues or pull requests. Describe the structure of a
  document (pages, object types, new effects) instead, or prepare a minimal synthetic example.
- **Manual checks:** test real CorelDRAW versions and documents with different layouts (text, curves, effects, multiple pages) and report
  what opened correctly and what did not. Remember: the version-marker substitution is unofficial and complex v27+ features may be lost.
- **Code and docs:** open an issue first for larger changes (new target versions, launcher/updater behavior, npm wrapper commands, history
  format, new dependencies). Keep the README's English and Russian sections in sync.

## Development

Requirements: Windows, Python 3.10+ (tested with Python 3.14), PowerShell 5.1+ or PowerShell 7, and a locally installed CorelDRAW 2024
(`CorelDRAW.Application.25` COM interface). Node.js 18+ is required only for the npm wrapper/package; the .NET Framework 4.x compiler
(built into Windows 10/11) is required only to rebuild `cdrDSave.exe`.

```powershell
git clone https://github.com/sunpole/cdrDSave.git
cd cdrDSave
python -m unittest discover -s tests -v
python -m py_compile src\cdrdsave.py src\cdrdsave_update.py gui\cdrdsave_gui.pyw
node --check bin\cdrdsave.mjs
```

Unit tests use only synthetic ZIP/RIFF data and updater helpers; they do not need CorelDRAW, network, or Node. A full conversion check
needs local CorelDRAW 25:

```powershell
python src\cdrdsave.py "C:\path\sample.cdr" 24 -o "C:\path\out.cdr"
```

For the GUI and launcher:

```powershell
pythonw gui\cdrdsave_gui.pyw
.\scripts\build-launcher.ps1          # rebuilds cdrDSave.exe from scripts\launcher\Program.cs
.\scripts\install.ps1                 # creates %USERPROFILE%\Tools\cdrDSave.lnk → cdrDSave.exe
```

The updater (`src/cdrdsave_update.py`) has `--check`, `--apply`, `--json` and `--gui` (dark Tk dialog; opened by «Обновления» or
`cdrDSave.exe --update`). `cdrdsave update` from npm uses the same module. `cdrdsave update --check` exits 0 when up to date, 10 when
an update is available, and 1 on error/unavailable.

For npm packaging (local, no publish):

```powershell
npm pack --dry-run
npm install -g .
cdrdsave --version
cdrdsave convert "C:\path\sample.cdr" 24 -o "C:\path\out.cdr"
```

## Structure rules

- Deferred roadmap is in [docs/ROADMAP.md](docs/ROADMAP.md) (public access, any CorelDRAW version, unified dependencies-first installer). Do not start those works without the owner's decision; they are scheduled for after December 2026.
- Keep the project root clean: user-facing launcher `cdrDSave.exe`, `package.json`, docs and folders. Put code in `src/`, `gui/`,
  `bin/`, `scripts/` and tests in `tests/`; do not move Python/PowerShell scripts back into the root.
- Keep the runtime dependency-free: Python standard library + Tkinter, PowerShell, locally installed CorelDRAW COM; Node.js built-ins
  only in `bin/cdrdsave.mjs`; the launcher uses C# 5 and .NET Framework 4.x only. No new Python packages, npm dependencies, or GitHub Actions.
- Never touch private directories, `.env` files, tokens, passwords, git/npm credential files, or private files. History
  (`%APPDATA%\cdrdsave\settings.json`) stores only file paths and the last target version; the journal does not include document contents.
- Do not overwrite the source CDR. The original file must stay byte-for-byte unchanged; outputs are written only to the chosen path
  and, with confirmation, overwrite an existing output file.
- The deterministic progress bar (0–100%) must reflect real stages reported by `convert_file(..., progress=...)`; do not replace it
  with an indeterminate animation or synthetic timer increments. Elapsed time must be measured from the actual conversion start.
- Keep the GUI dark theme tokens, one primary accent, non-color selection cues (`✓`), focus states, and comfortable contrast
  (normal text at least 4.5:1). Preserve the 10-item recent files list with empty/missing states, the journal window, and the «Обновления» entry.
- Updater rules: network only on explicit user action; no background checks or telemetry; never read/store/print tokens; git updates are
  fast-forward only and blocked on dirty/diverged trees; npm updates use the fixed package name `cdrdsave`; no arbitrary download URLs.
- Launcher rules: the exe only locates `pythonw.exe` and starts local scripts (GUI by default, updater with `--update`); no embedded
  Python runtime, no self-replacement while running, no secrets. Rebuild it after changing `scripts/launcher/Program.cs`.
- Add or update tests for behavior changes in `src/cdrdsave.py`, `src/cdrdsave_update.py`, and the npm wrapper; document manual checks
  (CorelDRAW version, tested input/target versions, result) in the PR and, if relevant, in [docs/VERIFICATION.md](docs/VERIFICATION.md).
- Update `CHANGELOG.md`, `VERSION.txt`, `package.json`, `README.md` and the version badge together for user-visible changes. Version
  source of truth: `VERSION.txt`.
- No GitHub Actions workflows: checks are run locally. Do not add secrets, private data, or unrelated formatting churn.
- Commit messages: clear imperative subject; for releases, `cdrDSave <version>: <short summary>`. Disclose AI assistance when AI helped.

## Pull requests

Use the pull request template and describe manual checks honestly. Write "not performed" for anything you did not test. Report warnings
and limitations instead of hiding them. By contributing, you agree that your contributions are licensed under the MIT License.
