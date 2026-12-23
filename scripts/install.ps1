#requires -Version 5.1
<#
.SYNOPSIS
Checks cdrDSave requirements and creates a shortcut for the current user.

.DESCRIPTION
cdrDSave runs directly from this repository checkout; nothing is copied and no
administrator rights are needed. The script checks Python 3.10+, pythonw.exe and
the CorelDRAW 25 COM registration (CorelDRAW.Application.25), then creates a
shortcut to cdrDSave.exe (preferred, no console) or to
pythonw.exe "gui\cdrdsave_gui.pyw" when the launcher is not built.

.PARAMETER ShortcutPath
Optional shortcut path. Default: %USERPROFILE%\Tools\cdrDSave.lnk

.PARAMETER Uninstall
Removes the shortcut created by this script. Project files are not touched.

.EXAMPLE
./scripts/install.ps1
./scripts/install.ps1 -ShortcutPath "$env:USERPROFILE\Desktop\cdrDSave.lnk"
./scripts/install.ps1 -Uninstall
#>
[CmdletBinding()]
param(
    [switch]$Uninstall,
    [string]$ShortcutPath
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
if (-not $ShortcutPath) {
    $ShortcutPath = Join-Path (Join-Path $HOME 'Tools') 'cdrDSave.lnk'
}

if ($Uninstall) {
    if (Test-Path -LiteralPath $ShortcutPath) {
        Remove-Item -LiteralPath $ShortcutPath -Force
        Write-Host "Removed shortcut: $ShortcutPath"
        Write-Host 'Project files were not changed.'
    }
    else {
        Write-Host "Shortcut not found: $ShortcutPath"
    }
    exit 0
}

$gui = Join-Path $root 'gui\cdrdsave_gui.pyw'
$engine = Join-Path $root 'src\cdrdsave.py'
$updater = Join-Path $root 'src\cdrdsave_update.py'
$icon = Join-Path $root 'assets\app.ico'
$launcher = Join-Path $root 'cdrDSave.exe'
foreach ($required in @($gui, $engine, $updater, $icon)) {
    if (-not (Test-Path -LiteralPath $required)) {
        throw "Required project file was not found: $required. Run the script from a cdrDSave checkout."
    }
}

# Locate pythonw.exe (GUI, no console) and python.exe (version check).
$pythonw = $null
$python = $null
$cmd = Get-Command pythonw.exe -ErrorAction SilentlyContinue
if ($cmd) { $pythonw = $cmd.Source }
$cmd = Get-Command python.exe -ErrorAction SilentlyContinue
if ($cmd) { $python = $cmd.Source }
if (-not $pythonw -and $python) {
    $candidate = Join-Path (Split-Path -Parent $python) 'pythonw.exe'
    if (Test-Path -LiteralPath $candidate) { $pythonw = $candidate }
}
if (-not $python -and $pythonw) {
    $candidate = Join-Path (Split-Path -Parent $pythonw) 'python.exe'
    if (Test-Path -LiteralPath $candidate) { $python = $candidate }
}
if (-not $pythonw -or -not (Test-Path -LiteralPath $pythonw)) {
    throw 'pythonw.exe was not found on PATH. Install Python 3.10+ and enable "Add python.exe to PATH".'
}
if (-not $python -or -not (Test-Path -LiteralPath $python)) {
    throw 'python.exe was not found next to pythonw.exe or on PATH.'
}

$versionCode = & $python -c "import sys; print(sys.version_info[0] * 100 + sys.version_info[1])" 2>$null
if ($LASTEXITCODE -ne 0 -or -not $versionCode -or [int]$versionCode -lt 310) {
    throw "Python 3.10 or newer is required (found: $versionCode)."
}

$comType = [Type]::GetTypeFromProgID('CorelDRAW.Application.25')
if (-not $comType) {
    throw 'CorelDRAW 2024 (v25) COM automation is not registered (CorelDRAW.Application.25). Install CorelDRAW 2024 (v25) first.'
}

$parent = Split-Path -Parent $ShortcutPath
if ($parent -and -not (Test-Path -LiteralPath $parent)) {
    New-Item -ItemType Directory -Force -Path $parent | Out-Null
}

$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($ShortcutPath)
if (Test-Path -LiteralPath $launcher) {
    $shortcut.TargetPath = $launcher
    $shortcut.Arguments = ''
    $shortcut.IconLocation = "$launcher,0"
} else {
    $shortcut.TargetPath = $pythonw
    $shortcut.Arguments = '"' + $gui + '"'
    $shortcut.IconLocation = $icon + ',0'
}
$shortcut.WorkingDirectory = $root
$shortcut.Description = 'cdrDSave - save CDR 27+ to older CorelDRAW versions locally'
$shortcut.WindowStyle = 1
$shortcut.Save()

Write-Host "Shortcut created: $ShortcutPath"
if (Test-Path -LiteralPath $launcher) {
    Write-Host "Target: $launcher"
} else {
    Write-Host "Target: $pythonw `"$gui`""
    Write-Host 'Note: cdrDSave.exe was not found; build it with ./scripts/build-launcher.ps1'
}
Write-Host 'CorelDRAW 25 COM: registered; Python: OK.'
Write-Host "Remove the shortcut later with: ./scripts/install.ps1 -Uninstall"
