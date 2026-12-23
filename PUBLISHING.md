# Publication checklist — cdrDSave

## Current state (2026-12-23)

- **Public GitHub repository:** <https://github.com/sunpole/cdrDSave> (`PUBLIC`, branch `main`, MIT License; GitHub Actions are not used; private vulnerability reporting enabled).
- **npm package:** [`cdrdsave@0.2.2`](https://www.npmjs.com/package/cdrdsave) — **published**, `latest` = `0.2.2`; 27 files, 590,4 kB packed / 772,7 kB unpacked, shasum `374b7badb833ee06d012268066375f6592e672c6`. Registry contains a service stub `0.0.0-stage` created on first publication (placeholder, not a working version; `latest` points to `0.2.2`).
- **Releases/tags:** `v0.1.0`, `v0.2.0`, `v0.2.1`, `v0.2.2`; `v0.2.2` Release includes `cdrDSave.exe` (53 760 B, SHA-256 `6015FC827E81D6384FE7F075217518375DBE88B66C2ABCA329E7A82417A48691`).
- **Install verified:** `npm install -g cdrdsave@0.2.2` → `cdrdsave --version` = `cdrDSave 0.2.2`, `cdrdsave update --check` → npm channel `up_to_date`; `npm install -g github:sunpole/cdrDSave` works anonymously; `cdrDSave.exe` launches GUI without console.
- **Note:** npm 0.2.2 tarball contains the README snapshot from before the public/publication status updates (the repository README is newer). A future version (for example 0.2.3) will refresh the npm page README.
- **Roadmap:** [docs/ROADMAP.md](docs/ROADMAP.md) — public access done; any CorelDRAW version, unified dependencies-first installer, winget/standalone client and signing remain deferred (not December 2026).

## Version source of truth

- `VERSION.txt` is the source of truth. Keep in sync: `VERSION.txt`, `package.json` (`version`), `README.md` (version badge + status), `CHANGELOG.md`, `docs/VERIFICATION.md`, issue template placeholder if needed.
- Launcher hash: `cdrDSave.exe` in git and in the GitHub Release must match; update `docs/VERIFICATION.md` / this file if the exe is rebuilt.
- npm package files are whitelisted in `package.json → files` (published 0.2.2 has 27 files); `demo/`, `__pycache__/`, `tests/`, internal docs (`AGENTS.md`, `CONTINUE_HERE.md`, `.github/`) are not included in the npm tarball.
- **Before the next release:** add `docs/INSTALL.md`, `docs/ARCHITECTURE.md`, `docs/MEDIA.md` and `PUBLISHING.md` to `package.json → files` so README links inside the npm package work (they are not in the already published 0.2.2 tarball).

## Release checklist

1. **Checks (local, no GitHub Actions):**
   ```powershell
   python -m unittest discover -s tests -v
   python -m py_compile src\cdrdsave.py src\cdrdsave_update.py gui\cdrdsave_gui.pyw
   node --check bin\cdrdsave.mjs
   npm pack --dry-run
   ```
   If `scripts/launcher/Program.cs` changed: `.\scripts\build-launcher.ps1` and commit the rebuilt `cdrDSave.exe`.
2. **Bump version** in `VERSION.txt`, `package.json`, `README.md` (badge/status), `CHANGELOG.md` (new section with date and checks/limits), `docs/VERIFICATION.md`.
3. **Update docs:** `docs/INSTALL.md`, `docs/ARCHITECTURE.md`, `PUBLISHING.md`, `docs/ROADMAP.md`, `SECURITY.md` / `CONTRIBUTING.md` if scope changed; check README claims against actual results and do not hide warnings/UNKNOWN items.
4. **Commit and push** to `main` (clear imperative subject, e.g. `cdrDSave 0.2.3: ...`). Working tree clean.
5. **Tag and GitHub Release:**
   ```powershell
   git tag -a v0.2.3 -m "cdrDSave 0.2.3"
   git push origin main v0.2.3
   gh release create v0.2.3 cdrDSave.exe --repo sunpole/cdrDSave --title "v0.2.3 — cdrDSave" --notes "..."
   ```
   Release notes: changes, checks, limits, npm publication status. Attach `cdrDSave.exe`; never attach secrets/private CDR files.
6. **Publish to npm (interactive web-auth/OTP; do not automate OTP):**
   - `npm publish` from non-interactive shell ends with `EOTP`; the owner confirms in the browser.
   - Open a visible PowerShell window in the project directory and run:
     ```powershell
     npm login --auth-type=web      # owner confirms login in the browser
     npm publish --access public    # prepublishOnly runs npm test; wait for exit 0
     ```
   - Registry processing may be asynchronous (tens of seconds to a few minutes). Do not retry blindly; check `npm view cdrdsave versions --json` first. If the version is already live, do not publish it again.
   - Never print/commit `.npmrc`, auth URLs, OTP codes or tokens.
7. **Verify from the public registry:**
   ```powershell
   npm view cdrdsave version dist-tags.latest dist.fileCount dist.unpackedSize dist.shasum --json
   npm install -g cdrdsave@0.2.2     # substitute the new version
   cdrdsave --version
   cdrdsave update --check           # npm channel -> up_to_date, exit 0
   ```
   Check `npm pack` file count matches registry `dist.fileCount`; check `cdrdsave@<version>` tarball install in a clean prefix if possible.
8. **Update records:** `CHANGELOG.md`/`docs/VERIFICATION.md` with publication facts (`latest`, file count, sizes, shasum), `CONTINUE_HERE.md`; update GitHub topics/homepage if needed; update club registries (`AI\docs\PROJECTS.md`, `MIGRATION_MAP.md`, `ACTIVE_WORK.md`) and PR reports where applicable.
9. **GitHub settings:** repository public; Issues enabled; private vulnerability reporting enabled; topics and description current; homepage `https://www.npmjs.com/package/cdrdsave`; Social preview (optional) uploaded manually from `docs/assets/cdrdsave-social.png` in Settings → Social preview.

## What not to do

- Do not commit secrets, tokens, personal paths, private CDR files, screenshots with private data, `demo/`, `__pycache__/`, logs or npm auth URLs.
- Do not enable GitHub Actions without the owner's decision; checks run locally.
- Do not use `git reset --hard`, force-push, or rewrite published history/tags as part of a normal release; version fixes go into a new version.
- Do not add runtime pip/npm dependencies or network calls in the engine/GUI; updater network only on explicit user action.
- Do not claim compatibility with CorelDRAW versions other than 2024 (v25) or lossless conversion; complex v27+ documents need manual verification.
