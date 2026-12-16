param(
    [int]$Port = 8765,
    [ValidateSet("dron", "esc", "gps", "controler")]
    [string]$Board = "dron"
)

$ErrorActionPreference = "Stop"
$RepoRoot = $PSScriptRoot
$Url = "http://127.0.0.1:$Port/HW/3d/index.html?board=$Board"

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host " Rocnikovka Dron - Barevny 3D prohlizec   " -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Oteviram: $Url" -ForegroundColor Green
Write-Host "Pro ukonceni serveru stiskni Ctrl+C." -ForegroundColor Yellow
Write-Host ""

# Open default browser shortly after server starts
Start-Job -ScriptBlock {
    param($u)
    Start-Sleep -Milliseconds 700
    Start-Process $u
} -ArgumentList $Url | Out-Null

# Prefer Python http.server if available (fast streaming for 16 MB GLB files)
$py = Get-Command python -ErrorAction SilentlyContinue
if ($py) {
    Set-Location $RepoRoot
    & python -m http.server $Port --bind 127.0.0.1
    exit $LASTEXITCODE
}

# Fallback: built-in .NET HttpListener (zero dependencies on Windows)
$MimeTypes = @{
    ".html" = "text/html; charset=utf-8"
    ".js"   = "application/javascript; charset=utf-8"
    ".css"  = "text/css; charset=utf-8"
    ".glb"  = "model/gltf-binary"
    ".gltf" = "model/gltf+json"
    ".stl"  = "model/stl"
    ".png"  = "image/png"
    ".jpg"  = "image/jpeg"
    ".svg"  = "image/svg+xml"
    ".json" = "application/json"
}

$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add("http://127.0.0.1:$Port/")
$listener.Start()
Write-Host "PowerShell HTTP server bezi na http://127.0.0.1:$Port/" -ForegroundColor Green

try {
    while ($listener.IsListening) {
        $ctx = $listener.GetContext()
        $reqPath = [System.Uri]::UnescapeDataString($ctx.Request.Url.AbsolutePath.TrimStart('/'))
        if ([string]::IsNullOrWhiteSpace($reqPath)) { $reqPath = "HW/3d/index.html" }

        $fullPath = [System.IO.Path]::GetFullPath((Join-Path $RepoRoot $reqPath))
        if (-not $fullPath.StartsWith($RepoRoot, [System.StringComparison]::OrdinalIgnoreCase) -or -not (Test-Path $fullPath -PathType Leaf)) {
            $ctx.Response.StatusCode = 404
            $ctx.Response.Close()
            continue
        }

        $ext = [System.IO.Path]::GetExtension($fullPath).ToLowerInvariant()
        $ctx.Response.ContentType = if ($MimeTypes.ContainsKey($ext)) { $MimeTypes[$ext] } else { "application/octet-stream" }
        $ctx.Response.Headers.Add("Cache-Control", "no-cache")

        $bytes = [System.IO.File]::ReadAllBytes($fullPath)
        $ctx.Response.ContentLength64 = $bytes.LongLength
        $ctx.Response.OutputStream.Write($bytes, 0, $bytes.Length)
        $ctx.Response.Close()
    }
}
finally {
    $listener.Stop()
    $listener.Close()
}
