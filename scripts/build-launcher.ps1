#requires -Version 5.1
<#
.SYNOPSIS
Builds cdrDSave.exe (WinExe launcher) from scripts\launcher\Program.cs.

.DESCRIPTION
Uses the .NET Framework 4.x C# compiler built into Windows (csc.exe); no SDK,
NuGet packages, or administrator rights are required. The launcher starts the
GUI via pythonw.exe (no console) and supports --update to open the updater.

.PARAMETER OutputPath
Output executable path. Default: <project root>\cdrDSave.exe

.EXAMPLE
./scripts/build-launcher.ps1
#>
[CmdletBinding()]
param(
    [string]$OutputPath
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$source = Join-Path $PSScriptRoot 'launcher\Program.cs'
$icon = Join-Path $root 'assets\app.ico'
if (-not $OutputPath) { $OutputPath = Join-Path $root 'cdrDSave.exe' }

if (-not (Test-Path -LiteralPath $source)) { throw "Source not found: $source" }
if (-not (Test-Path -LiteralPath $icon)) { throw "Icon not found: $icon" }

$cscCandidates = @(
    (Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'),
    (Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319\csc.exe')
)
$csc = $cscCandidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (-not $csc) {
    throw 'C# compiler (csc.exe, .NET Framework 4.x) was not found. Install .NET Framework 4.x or build on Windows 10/11.'
}

$outDir = Split-Path -Parent $OutputPath
if ($outDir -and -not (Test-Path -LiteralPath $outDir)) {
    New-Item -ItemType Directory -Force -Path $outDir | Out-Null
}

$cscArgs = @(
    '/nologo',
    '/target:winexe',
    '/optimize+',
    "/out:$OutputPath",
    "/win32icon:$icon",
    '/reference:System.Windows.Forms.dll',
    $source
)
& $csc @cscArgs
if ($LASTEXITCODE -ne 0) {
    throw "csc.exe failed with exit code $LASTEXITCODE"
}
$item = Get-Item -LiteralPath $OutputPath
$hash = (Get-FileHash -LiteralPath $OutputPath -Algorithm SHA256).Hash
Write-Host "Built launcher: $($item.FullName)"
Write-Host "Size: $($item.Length) bytes; SHA-256: $hash"
