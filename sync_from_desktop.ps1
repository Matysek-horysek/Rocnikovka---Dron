$ErrorActionPreference = "Stop"

$RepoRoot = $PSScriptRoot
$DesktopRoot = "C:\Users\matya\Desktop"
$Projects = @("Dron_Controler", "Dron_GPS", "Dron", "Dron_ESC")

foreach ($p in $Projects) {
    $src = Join-Path $DesktopRoot $p
    if (-not (Test-Path $src)) {
        Write-Error "Missing source folder: $src"
        exit 1
    }
}

$HwRoot = Join-Path $RepoRoot "HW"
New-Item -ItemType Directory -Force -Path $HwRoot | Out-Null

foreach ($p in $Projects) {
    $src = Join-Path $DesktopRoot $p
    $dst = Join-Path $HwRoot $p
    Write-Output "Syncing $p -> $dst"
    & robocopy $src $dst /MIR /R:1 /W:1 /NFL /NDL /NJH /NJS /XD ".git" ".history" "*-backups" "_autosave-*" /XF "*.lck" "~*.lck" "*.bak" "*.kicad_pcb-bak" "*.kicad_sch-bak" "*.kicad_prl" "fp-info-cache" "*-cache.lib" "*.tmp" "*.log" "Thumbs.db" "desktop.ini" ".DS_Store"
    if ($LASTEXITCODE -ge 8) {
        Write-Error "Robocopy failed for $p with exit code $LASTEXITCODE"
        exit $LASTEXITCODE
    }
}

Write-Output "Sync completed successfully."
exit 0
