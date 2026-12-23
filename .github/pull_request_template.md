## Summary

<!-- What does this PR change, and why? Link related issues. -->

## Manual checks

<!-- Windows version, Python version, CorelDRAW version, input CDR version -> target version, GUI/CLI, what you ran and what you saw. Write "not performed" if not applicable. -->

## Checklist

- [ ] `python -m unittest discover -s tests -v` passes and `python -m py_compile src\cdrdsave.py src\cdrdsave_update.py gui\cdrdsave_gui.pyw` passes.
- [ ] For npm wrapper changes: `node --check bin\cdrdsave.mjs` passes and `npm pack --dry-run` looks correct.
- [ ] For user-visible changes: `CHANGELOG.md`, `VERSION.txt`, `package.json`, `README.md` and the version badge are updated.
- [ ] Tests added or updated for behavior changes.
- [ ] No network calls in the engine/GUI/launcher (network only in the updater on explicit request), no telemetry, no new runtime dependencies.
- [ ] Launcher rebuilt with `scripts/build-launcher.ps1` if `scripts/launcher/Program.cs` changed.
- [ ] Report warnings and compatibility limits preserved (version substitution is unofficial).
- [ ] No secrets, no private CDR files or artwork, no unrelated formatting churn.
- [ ] I agree my contributions are licensed under the MIT License.
