# Updates an installed Marshmallow from its source folder: waits for the editor to close, builds a newer installer there (./gradlew packageMsi), installs it over the old
# one (for this user only: no administrator needed) and starts the new Marshmallow. Marshmallow runs this in a window of its own; arguments: the source folder, the folder of
# the running program's `app` folder.
param([string]$Source, [string]$AppDir)
$ErrorActionPreference = 'Continue'
$Host.UI.RawUI.WindowTitle = 'Updating Marshmallow'
$installDir = Split-Path -Parent $AppDir
$exe = Join-Path $installDir 'Marshmallow.exe'

function Finish($message, $ok) {
    if ($ok) { Write-Host $message -ForegroundColor Green } else { Write-Host $message -ForegroundColor Red }
    if (-not $ok) {
        Write-Host ''
        Read-Host 'Press Enter to close this window (the installed Marshmallow stays as it was)' | Out-Null
    }
    if (Test-Path $exe) { Start-Process $exe }
    exit $(if ($ok) { 0 } else { 1 })
}

Write-Host "Updating Marshmallow from $Source"
Write-Host 'Waiting for Marshmallow to close...'
for ($i = 0; $i -lt 100; $i++) {
    $running = Get-Process | Where-Object { $_.Path -and $_.Path.StartsWith($installDir, [System.StringComparison]::OrdinalIgnoreCase) }
    if (-not $running) { break }
    Start-Sleep -Milliseconds 300
}

if (-not (Test-Path (Join-Path $Source 'gradlew.bat'))) { Finish "The source folder $Source has no gradlew.bat: it moved or was deleted." $false }

Write-Host ''
Write-Host 'Building the new version (this takes a few minutes)...'
Push-Location $Source
& .\gradlew.bat -q packageMsi
$code = $LASTEXITCODE
Pop-Location
if ($code -ne 0) { Finish 'The build failed (see above).' $false }

$msi = Get-ChildItem (Join-Path $Source 'build\package\msi\*.msi') -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if (-not $msi) { Finish 'The build made no installer.' $false }

Write-Host ''
Write-Host "Installing $($msi.Name)..."
$p = Start-Process msiexec.exe -ArgumentList "/i `"$($msi.FullName)`" /passive /norestart" -Wait -PassThru
if ($p.ExitCode -ne 0) { Finish "The installer stopped with code $($p.ExitCode)." $false }
Finish 'Updated. Starting Marshmallow.' $true
