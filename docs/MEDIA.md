# Media assets — cdrDSave

These assets are used in the GitHub README, release/repository previews and documentation. Screenshots are captured from the real cdrDSave 0.2.x GUI on Windows 11; demo paths are kept inside the project-local `demo/` folder (ignored by git) and no personal user paths are visible. Do not fabricate UI screenshots with AI.

## Existing assets

| File | Size | Purpose / content |
|---|---|---|
| `docs/assets/cdrdsave-overview-dark.png` | 1016×799 PNG (about 93 KB) | Main README hero: GUI after saving `SUMMIT_240х330х100.cdr` v27.3 → CDR 19 via CorelDRAW 25; 100% green progress, 10.5 s elapsed, 10 recent files, «Обновления» in footer, blue CDR icon in title bar/header |
| `docs/assets/cdrdsave-ready-dark.png` | 1016×799 PNG (about 92 KB) | Ready state: original selected, target 19 selected, 0%, empty progress, recent files and «Обновления» visible |
| `docs/assets/cdrdsave-social.png` | 1280×640 PNG | Social preview banner: dark background, left icon/title «cdrDSave», «CDR 27+ → 24 / 19 / 16», bullet about local re-save through CorelDRAW 25 COM without CorelDRAW 27+, badges; right real GUI screenshot |
| `assets/app.ico` | ICO, 9 sizes 16–256 | Application icon: blue rounded square, white CDR page with folded corner and `CDR`, blue save badge with down arrow (unique cdrDSave icon, replaces the old generic blue download arrow) |
| `assets/app-40.png`, `assets/app-64.png` | PNG 40×40, 64×64 | Small raster versions of the application icon |
| `assets/folder-20.png`, `assets/folder-24.png`, `assets/history-56.png` | PNG | GUI interface icons (folder / recent history) |

## How the screenshots were captured

- GUI screenshots were taken with `PrintWindow` of the real Tk window (1016×799, Windows 11 Pro, 100% scaling, Python 3.14.10 / Tk 9.0.4, CorelDRAW 2024 25.2.1.313).
- Demo source and output files were temporary copies of the simple 1-page test layout placed in `demo/` inside the project (excluded via `.gitignore` and `.git/info/exclude`); the demo folder is not committed. Demo paths in screenshots are `…\063_cdrDSave\demo`, without `C:\Users\...`.
- The window in the screenshots uses the 0.2.x dark theme, the new blue CDR icon (title bar and header), deterministic progress, and the «Обновления» footer button. The e2e run shown in the hero took 10.5 s (elapsed time varies by CorelDRAW startup; earlier runs were ~10.8–15.3 s).
- `cdrdsave-social.png` was composed locally from the real `docs/assets/cdrdsave-overview-dark.png` screenshot, `assets/app.ico` and text/background shapes (build-time Pillow script, not part of the app).

## Updating media

1. Keep the `demo/` folder local for captures; never put it in git and never save screenshots with real personal paths, private documents or tokens.
2. Capture at 100% scaling with the window fully visible; update `docs/assets/cdrdsave-overview-dark.png` and `cdrdsave-ready-dark.png` if the UI changes visibly (text, footer buttons, icons, layout).
3. Regenerate `docs/assets/cdrdsave-social.png` (1280×640) so it matches the current UI/version tagline and the new icon.
4. Upload `docs/assets/cdrdsave-social.png` to GitHub **Settings → Social preview** manually if repository social preview should show it; GitHub README hero uses the relative `docs/assets/cdrdsave-overview-dark.png` link.
5. Update this file and, if screenshots/claims changed, `docs/VERIFICATION.md` and `CHANGELOG.md`.

## Alt text / captions

- Hero: `cdrDSave after saving a CDR v27 file to version 19 in CorelDRAW 25` / «Интерфейс cdrDSave после сохранения CDR v27 в версию 19 через CorelDRAW 25».
- Caption should mention: real progress 100%, elapsed time, 10 recent files, «Обновления» (and that the icon in title/taskbar is the blue cdrDSave icon).
- Honest limits remain: version-marker substitution is unofficial; complex v27+ documents must be checked manually; Python 3.10+ and CorelDRAW 25 are required.
