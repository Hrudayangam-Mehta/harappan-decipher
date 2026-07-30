<#
.SYNOPSIS
    serve.ps1 — repo-owned runtime for the Project Moenjodaro web portal.

.DESCRIPTION
    Implements MASTER SETUP DOC v2, Rule 4: "Every deliverable must be reproducible
    from tracked state by a runtime the project owns. No session-scoped tooling on
    the critical path (our web server died with a temp folder)."

    This script is idempotent. Each run:
      1. Ensures a repo-local Node.js v20.19.4 exists at tools/node-v20.19.4-win-x64/
         (downloads + extracts the official nodejs.org zip if missing; tools/ is
         gitignored at the repo root).
      2. Ensures web/node_modules exists (npm ci from the tracked package-lock.json).
      3. Rebuilds the site if web/.next is missing OR -Rebuild was passed
         (npm run build => prebuild regenerates web/public/data/*.json from the
         curation gate + derived layers, then next build).
      4. Kills any stale server (port owner, recorded PID, repo-local node.exe).
      5. Starts `next start` on the given port (default 8420), detached, logging to
         logs/next_server.{out,err}.log, PID recorded in logs/next_server.pid.
      6. Health-checks http://localhost:<port>/ until it returns 200 (60 s budget).

.PARAMETER Rebuild
    Force a full data regeneration + next build even if web/.next exists.
    Required after any curation-gate or graph JSON change (v2 refresh artery).

.PARAMETER Port
    TCP port for the server. Default 8420.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts/serve.ps1 -Rebuild
#>
[CmdletBinding()]
param(
    [switch]$Rebuild,
    [int]$Port = 8420
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

# ---------------------------------------------------------------- paths
$ProjectRoot = Split-Path -Parent $PSScriptRoot          # project-moenjodaro/
$WebDir      = Join-Path $ProjectRoot "web"
$ToolsDir    = Join-Path $ProjectRoot "tools"
$LogsDir     = Join-Path $ProjectRoot "logs"
$PidFile     = Join-Path $LogsDir "next_server.pid"

$NodeVersion = "v20.19.4"
$NodeDirName = "node-$NodeVersion-win-x64"
$NodeDir     = Join-Path $ToolsDir $NodeDirName
$NodeExe     = Join-Path $NodeDir "node.exe"
$NpmCmd      = Join-Path $NodeDir "npm.cmd"

if (-not (Test-Path $LogsDir)) { New-Item -ItemType Directory -Force -Path $LogsDir | Out-Null }

# ------------------------------------------- 1. repo-local Node runtime
if (-not (Test-Path $NodeExe)) {
    Write-Host "[serve] Node $NodeVersion not found at $NodeExe -- downloading official zip..."
    New-Item -ItemType Directory -Force -Path $ToolsDir | Out-Null
    $zipUrl  = "https://nodejs.org/dist/$NodeVersion/$NodeDirName.zip"
    $zipPath = Join-Path $ToolsDir "$NodeDirName.zip"
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -Uri $zipUrl -OutFile $zipPath -UseBasicParsing
    Write-Host "[serve] Extracting $zipPath ..."
    Expand-Archive -Path $zipPath -DestinationPath $ToolsDir -Force
    Remove-Item $zipPath -Force -Confirm:$false
    if (-not (Test-Path $NodeExe)) {
        throw "[serve] node.exe still missing after extraction: $NodeExe"
    }
}
$nodeV = & $NodeExe --version
Write-Host "[serve] Using repo-local node $nodeV at $NodeExe"

# repo-local node first on PATH so npm and any child process resolve to it
$env:PATH = "$NodeDir;$env:PATH"

# ------------------------------------------------------ 2. dependencies
if (-not (Test-Path (Join-Path $WebDir "node_modules"))) {
    Write-Host "[serve] web/node_modules missing -- npm ci from tracked lockfile..."
    Push-Location $WebDir
    & $NpmCmd ci
    $npmOk = ($LASTEXITCODE -eq 0)
    Pop-Location
    if (-not $npmOk) { throw "[serve] npm ci failed" }
}

# ---------------------------------------------------- 3. build if needed
$NextBuildId = Join-Path $WebDir ".next\BUILD_ID"
$needBuild = $false
if ($Rebuild) { $needBuild = $true }
if (-not (Test-Path $NextBuildId)) { $needBuild = $true }
if ($needBuild) {
    Write-Host "[serve] Building: npm run build (prebuild regenerates public/data, then next build)..."
    Push-Location $WebDir
    & $NpmCmd run build
    $buildOk = ($LASTEXITCODE -eq 0)
    Pop-Location
    if (-not $buildOk) { throw "[serve] next build failed" }
} else {
    Write-Host "[serve] Existing web/.next build found -- skipping build (pass -Rebuild to force)."
}

# ------------------------------------------------- 4. kill stale servers
# (a) whatever currently owns the port
$staleOwners = @()
try {
    $staleOwners = @(Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction Stop |
        Select-Object -ExpandProperty OwningProcess -Unique)
} catch {}
foreach ($ownerPid in $staleOwners) {
    try {
        Stop-Process -Id $ownerPid -Force -Confirm:$false -ErrorAction Stop
        Write-Host "[serve] Killed stale PID $ownerPid (was listening on port $Port)"
    } catch {}
}
# (b) PID recorded by a previous run of this script
if (Test-Path $PidFile) {
    $recordedPid = (Get-Content $PidFile | Select-Object -First 1)
    try {
        Stop-Process -Id ([int]$recordedPid) -Force -Confirm:$false -ErrorAction Stop
        Write-Host "[serve] Killed recorded PID $recordedPid from $PidFile"
    } catch {}
}
# (c) any node.exe running out of our repo-local tools dir
try {
    Get-Process node -ErrorAction Stop | Where-Object { $_.Path -like "$ToolsDir*" } | ForEach-Object {
        try {
            Stop-Process -Id $_.Id -Force -Confirm:$false -ErrorAction Stop
            Write-Host "[serve] Killed repo-local node PID $($_.Id)"
        } catch {}
    }
} catch {}

# --------------------------------------------------- 5. start the server
$outLog  = Join-Path $LogsDir "next_server.out.log"
$errLog  = Join-Path $LogsDir "next_server.err.log"
$nextBin = Join-Path $WebDir "node_modules\next\dist\bin\next"
$proc = Start-Process -FilePath $NodeExe `
    -ArgumentList @($nextBin, "start", "-p", "$Port") `
    -WorkingDirectory $WebDir `
    -RedirectStandardOutput $outLog `
    -RedirectStandardError $errLog `
    -WindowStyle Hidden -PassThru
Set-Content -Path $PidFile -Value $proc.Id -Encoding ascii
Write-Host "[serve] Started next start (PID $($proc.Id)) on port $Port; logs at $outLog / $errLog"

# ------------------------------------------------------- 6. health check
$deadline = (Get-Date).AddSeconds(60)
$status = 0
while ((Get-Date) -lt $deadline) {
    try {
        $resp = Invoke-WebRequest -Uri "http://localhost:$Port/" -UseBasicParsing -TimeoutSec 5
        $status = [int]$resp.StatusCode
        if ($status -eq 200) { break }
    } catch {
        Start-Sleep -Milliseconds 800
    }
}
if ($status -eq 200) {
    Write-Host "[serve] OK  http://localhost:$Port/  -> 200"
    exit 0
} else {
    Write-Host "[serve] FAIL http://localhost:$Port/ did not return 200 within 60 s; see $errLog"
    exit 1
}
