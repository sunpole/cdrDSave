## Summary

<!-- What does this PR change, and why? Link related issues. -->

## Manual checks

<!-- Windows version, Python version, CorelDRAW version, input CDR version -> target version, GUI/CLI, what you ran and what you saw. Write "not performed" if not applicable. -->

## Checklist

- [ ] `python -m unittest discover -s tests -v` passes.
- [ ] `python -m py_compile cdrdsave.py cdrdsave_gui.pyw` passes.
- [ ] For user-visible changes: `CHANGELOG.md`, `VERSION.txt`, and the version badge in `README.md` are updated.
- [ ] Tests added or updated for behavior changes.
- [ ] No network calls, no telemetry, no new runtime dependencies beyond the Python standard library + Tkinter.
- [ ] Report warnings and compatibility limits preserved (version substitution is unofficial).
- [ ] No secrets, no private CDR files or artwork, no unrelated formatting churn.
- [ ] I agree my contributions are licensed under the MIT License.
