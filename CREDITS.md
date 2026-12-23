# Credits and AI disclosure

## Author and maintainer

- **Anton Mahomedov (sunpole)** - [github.com/sunpole](https://github.com/sunpole) · Telegram [@SunPole](https://t.me/SunPole)

## AI-assisted development

This project was developed with the help of AI:

- **DeepSeek V4.1 Flash 1214** - design discussions, code, tests, documentation, and repository preparation.
  Reasoning effort for this project session: not recorded (`unknown`). Every published change is expected to pass the repository's tests.

## Runtime and design

- **Python** (Python Software Foundation License) and **Tkinter / Tcl/Tk** (BSD-style licenses) - the application and GUI toolkit; no third-party Python packages are required at runtime.
- **PowerShell** (Microsoft) - invokes the installed CorelDRAW COM automation interface (`CorelDRAW.Application.25`).
- **Node.js and npm** (Node.js MIT-style license; npm Artistic-2.0) - optional terminal wrapper (`bin/cdrdsave.mjs`, built-ins only) and npm package installation/updates; not bundled, must be installed by the user for the npm workflow.
- **.NET Framework 4.x / C# compiler (`csc.exe`)** (Microsoft) - used to build the tiny WinExe launcher `cdrDSave.exe` from the included `scripts/launcher/Program.cs`; the launcher uses Windows Forms only for optional message boxes. No NuGet packages or SDK are required.
- **CorelDRAW** is a trademark of Corel Corporation / Alludo. This project is not affiliated with or endorsed by Corel; it only automates a locally installed, licensed copy.
- Application and interface icons were generated for this project; Pillow (MIT-CMU / HPND license) was used only as a local build-time tool for icon generation and is not a runtime dependency.
- Interface fonts are the system **Segoe UI Variable** family shipped with Windows 11; no font files are bundled.

## Assets

- `assets/app.ico`, `assets/app-40.png`, `assets/app-64.png` and `docs/assets/cdrdsave-social.png` - project icons and preview generated for cdrDSave.
- `docs/assets/cdrdsave-overview-dark.png`, `docs/assets/cdrdsave-ready-dark.png` - screenshots of the local cdrDSave GUI on demo files.
