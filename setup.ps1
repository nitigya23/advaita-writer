# ============================================================
#  LinkedIn Agent — One-Click Setup Script (PowerShell)
# ============================================================
# Run this from the project root:
#   powershell -ExecutionPolicy Bypass -File setup.ps1

param(
    [string]$PgUser     = "postgres",
    [string]$PgPassword = "230505",
    [string]$PgDb       = "advaita_pipeline",
    [string]$PgPort     = "5432"
)

$ErrorActionPreference = "Stop"
$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Definition

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  LinkedIn Agent — Setup" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# ------------------------------------------------------------------
# STEP 1: Check Python
# ------------------------------------------------------------------
Write-Host "[1/5] Checking Python installation..." -ForegroundColor Yellow
try {
    $pyVer = python --version 2>&1
    Write-Host "      ✅ $pyVer" -ForegroundColor Green
} catch {
    Write-Host "      ❌ Python not found. Please install Python 3.10+ from https://python.org" -ForegroundColor Red
    exit 1
}

# ------------------------------------------------------------------
# STEP 2: Install Python dependencies
# ------------------------------------------------------------------
Write-Host "[2/5] Installing Python dependencies..." -ForegroundColor Yellow
pip install -r "$ProjectDir\requirements.txt" --quiet
if ($LASTEXITCODE -eq 0) {
    Write-Host "      ✅ Python packages installed." -ForegroundColor Green
} else {
    Write-Host "      ❌ pip install failed." -ForegroundColor Red
    exit 1
}

# ------------------------------------------------------------------
# STEP 3: Locate psql (PostgreSQL client)
# ------------------------------------------------------------------
Write-Host "[3/5] Locating PostgreSQL..." -ForegroundColor Yellow
$psqlPath = $null

# Common PostgreSQL install paths on Windows
$searchPaths = @(
    "C:\Program Files\PostgreSQL\*\bin\psql.exe",
    "C:\Program Files (x86)\PostgreSQL\*\bin\psql.exe",
    "$env:LOCALAPPDATA\Programs\PostgreSQL\*\bin\psql.exe"
)

foreach ($pattern in $searchPaths) {
    $found = Get-Item $pattern -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) {
        $psqlPath = $found.FullName
        break
    }
}

# Also try PATH
if (-not $psqlPath) {
    $psqlPath = (Get-Command psql -ErrorAction SilentlyContinue)?.Source
}

if (-not $psqlPath) {
    Write-Host ""
    Write-Host "      ❌ PostgreSQL (psql) not found on this machine." -ForegroundColor Red
    Write-Host ""
    Write-Host "  ► Please install PostgreSQL first:" -ForegroundColor Cyan
    Write-Host "    https://www.postgresql.org/download/windows/" -ForegroundColor White
    Write-Host ""
    Write-Host "  During installation, use these settings to match .env:" -ForegroundColor Cyan
    Write-Host "    • Superuser password : $PgPassword" -ForegroundColor White
    Write-Host "    • Port               : $PgPort" -ForegroundColor White
    Write-Host ""
    Write-Host "  After installation, re-run this script." -ForegroundColor Cyan
    Write-Host ""
    exit 1
} else {
    Write-Host "      ✅ Found psql at: $psqlPath" -ForegroundColor Green
    $psqlDir = Split-Path -Parent $psqlPath
    $env:Path = "$psqlDir;$env:Path"
}

# ------------------------------------------------------------------
# STEP 4: Create database if it doesn't exist
# ------------------------------------------------------------------
Write-Host "[4/5] Setting up database '$PgDb'..." -ForegroundColor Yellow

$env:PGPASSWORD = $PgPassword

# Check if DB exists
$dbExists = & $psqlPath -U $PgUser -p $PgPort -h localhost -tAc "SELECT 1 FROM pg_database WHERE datname='$PgDb';" postgres 2>&1
if ($dbExists -match "1") {
    Write-Host "      ℹ️  Database '$PgDb' already exists." -ForegroundColor Cyan
} else {
    Write-Host "      Creating database '$PgDb'..." -ForegroundColor White
    & $psqlPath -U $PgUser -p $PgPort -h localhost -c "CREATE DATABASE $PgDb;" postgres
    if ($LASTEXITCODE -eq 0) {
        Write-Host "      ✅ Database created." -ForegroundColor Green
    } else {
        Write-Host "      ❌ Failed to create database. Check PostgreSQL is running and credentials are correct." -ForegroundColor Red
        exit 1
    }
}

# Apply schema
Write-Host "      Applying schema..." -ForegroundColor White
$schemaOutput = & $psqlPath -U $PgUser -p $PgPort -h localhost -d $PgDb -f "$ProjectDir\schema.sql" 2>&1
Write-Host "      ✅ Schema applied." -ForegroundColor Green

# ------------------------------------------------------------------
# STEP 5: Verify connection via Python
# ------------------------------------------------------------------
Write-Host "[5/5] Verifying full setup..." -ForegroundColor Yellow
$testResult = python "$ProjectDir\db_utils.py" --test 2>&1
Write-Host $testResult

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  ✅ Setup Complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "  To run the pipeline agents (in order):" -ForegroundColor White
Write-Host "    python discovery_agent.py" -ForegroundColor Gray
Write-Host "    python relevance_agent.py" -ForegroundColor Gray
Write-Host "    python content_strategy_agent.py" -ForegroundColor Gray
Write-Host "    python writer_agent.py" -ForegroundColor Gray
Write-Host "    python brand_alignment_agent.py" -ForegroundColor Gray
Write-Host "    python ranking_approval_agent.py" -ForegroundColor Gray
Write-Host ""
Write-Host "  To launch the Streamlit dashboard:" -ForegroundColor White
Write-Host "    python -m streamlit run dashboard.py" -ForegroundColor Gray
Write-Host ""
