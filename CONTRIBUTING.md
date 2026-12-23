# Contributing to cdrDSave

Спасибо за интерес! / Thank you for your interest! Bug reports, tests, documentation fixes, and careful improvements are welcome.

cdrDSave is a local Windows utility: it repackages version markers in a temporary copy of a CorelDRAW CDR file and saves it to an older
CDR version through a locally installed **CorelDRAW 2024 (v25)** COM automation. It is developed with AI assistance - see [CREDITS.md](CREDITS.md).

## Ways to help

- **Bug reports:** use the bug report issue template. Include the cdrDSave version or commit, Windows version, Python version,
  CorelDRAW version, whether you used the GUI or CLI, the source CDR version and target version, steps to reproduce, and the exact error text.
- **Test files:** attach only files you are allowed to share. **Never post private or confidential CDR files, customer artwork, fonts,
  personal paths, tokens, or screenshots with private data** in issues or pull requests. Describe the structure of a document (pages,
  object types, new effects) instead, or prepare a minimal synthetic example.
- **Manual checks:** test real CorelDRAW versions and documents with different layouts (text, curves, effects, multiple pages) and report
  what opened correctly and what did not. Remember: the version-marker substitution is unofficial and complex v27+ features may be lost.
- **Code and docs:** open an issue first for larger changes (new target versions, GUI behavior, history format, new dependencies).
  Keep the README's English and Russian sections in sync.

## Development

Requirements: Windows, Python 3.10+ (tested with Python 3.14), PowerShell 5.1+ or PowerShell 7, and a locally installed
CorelDRAW 2024 (`CorelDRAW.Application.25` COM interface).

```powershell
git clone https://github.com/sunpole/cdrDSave.git
cd cdrDSave
python -m unittest discover -s tests -v
python -m py_compile cdrdsave.py cdrdsave_gui.pyw
```

Unit tests use only synthetic ZIP/RIFF data and do not need CorelDRAW. A full conversion check needs a local CorelDRAW 25 installation:

```powershell
python cdrdsave.py "C:\path\sample.cdr" 24 -o "C:\path\out.cdr"
```

For the GUI:

```powershell
pythonw cdrdsave_gui.pyw
```

`./scripts/install.ps1` checks the requirements and creates a `cdrDSave.lnk` shortcut in `%USERPROFILE%\Tools` (no admin rights,
no network, no files are copied). `./scripts/install.ps1 -ShortcutPath <path>` creates the shortcut somewhere else.

## Guidelines

- Keep the runtime dependency-free: Python standard library + Tkinter, PowerShell, and the locally installed CorelDRAW COM server.
  No network calls, no telemetry, no new Python packages (Pillow is used only as a build-time tool for icons).
- Never touch `E:\!CODE_CLUB\AI\private`, `.env`, tokens, passwords, or private files. History (`%APPDATA%\cdrdsave\settings.json`)
  stores only file paths and the last target version; the journal does not include document contents.
- Do not overwrite the source CDR. The original file must stay byte-for-byte unchanged; outputs are written only to the chosen path
  and, with confirmation, overwrite an existing output file.
- The deterministic progress bar (0–100%) must reflect real stages reported by `convert_file(..., progress=...)`; do not replace it
  with an indeterminate animation or synthetic timer increments. Elapsed time must be measured from the actual conversion start.
- Keep the GUI dark theme tokens, one primary accent, non-color selection cues (`✓`), focus states, and comfortable contrast
  (normal text at least 4.5:1). Preserve the 10-item recent files list with empty/missing states and the separate journal window.
- Add or update a unit test for behavior changes in `cdrdsave.py`; when changing CorelDRAW interaction, document the manual check
  (CorelDRAW version, tested input/target versions, result) in the PR and, if relevant, in [docs/VERIFICATION.md](docs/VERIFICATION.md).
- Update `CHANGELOG.md` and `VERSION.txt` for user-visible changes. Version source of truth: `VERSION.txt`; keep it, `CHANGELOG.md`,
  `README.md`, and the version badge in sync.
- No GitHub Actions workflows: checks are run locally. Do not add secrets, private data, or unrelated formatting churn.
- Commit messages: clear imperative subject; for releases, `cdrDSave <version>: <short summary>`. Disclose AI assistance when AI helped.

## Pull requests

Use the pull request template and describe manual checks honestly. Write "not performed" for anything you did not test. Report warnings
and limitations instead of hiding them. By contributing, you agree that your contributions are licensed under the MIT License.
