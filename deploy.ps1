Write-Host "==== DeliverySetu Deployment Helper ===="
Write-Host "This script will help you deploy to Vercel."
Write-Host "It will automatically install Node.js and Vercel CLI if missing."
Write-Host ""

# 1. Git Setup
Write-Host "[1/3] Checking Git status..."
if (Get-Command "git" -ErrorAction SilentlyContinue) {
    if (-not (Test-Path ".git")) {
        Write-Host "Initializing new Git repository..."
        git init
        # Configure Git Identity
        git config user.email "harsh01yadav08@gmail.com"
        git config user.name "Harsh Yadav"
    }
    else {
        # Ensure config exists even for existing repo
        git config user.email "harsh01yadav08@gmail.com"
        git config user.name "Harsh Yadav"
    }
    git add .
    git commit -m "Auto-commit for deployment"
    Write-Host "✅ Git setup complete."
}
else {
    Write-Host "❌ Git not found. Please install Git first."
    exit
}

# 2. Dependency Check & Installation
Write-Host ""
Write-Host "[2/3] Checking dependencies..."

# Function to refresh environment variables without restart
function Refresh-Env {
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")
}

# Check Node.js
if (-not (Get-Command "node" -ErrorAction SilentlyContinue)) {
    Write-Host "⚠️ Node.js not found. Installing via Winget..."
    winget install -e --id OpenJS.NodeJS --accept-package-agreements --accept-source-agreements
    
    Write-Host "Refreshing environment variables..."
    Refresh-Env
    
    if (-not (Get-Command "node" -ErrorAction SilentlyContinue)) {
        Write-Host "❌ Node.js installed but not detected. Please restart your terminal and run this script again."
        exit
    }
    else {
        Write-Host "✅ Node.js installed successfully."
    }
}
else {
    Write-Host "✅ Node.js is already installed."
}

# Check Vercel CLI
if (-not (Get-Command "vercel" -ErrorAction SilentlyContinue)) {
    Write-Host "⚠️ Vercel CLI not found. Installing via npm..."
    npm install -g vercel
    Refresh-Env
    Write-Host "✅ Vercel CLI installed."
}
else {
    Write-Host "✅ Vercel CLI is ready."
}

# 3. Vercel Deployment
Write-Host ""
Write-Host "[3/3] Launching Vercel Deployment..."

# Run Vercel interactively
cmd /c "vercel --prod"

Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
