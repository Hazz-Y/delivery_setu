Write-Host "==== DeliverySetu Deployment Helper ===="
Write-Host "This script will help you deploy to Vercel."
Write-Host ""

# 1. Git Setup
Write-Host "[1/2] Checking Git status..."
if (Get-Command "git" -ErrorAction SilentlyContinue) {
    if (-not (Test-Path ".git")) {
        Write-Host "Initializing new Git repository..."
        git init
        # Configure Git Identity
        git config user.email "harsh01yadav08@gmail.com"
        git config user.name "Harsh Yadav"
    }
    git add .
    git commit -m "Auto-commit for deployment"
    Write-Host "✅ Git setup complete."
}
else {
    Write-Host "❌ Git not found in PATH. Please ensure Git is installed."
}

# 2. Vercel Deployment
Write-Host ""
Write-Host "[2/2] Launching Vercel..."

if (Get-Command "vercel" -ErrorAction SilentlyContinue) {
    # Run Vercel interactively
    cmd /c "vercel"
}
elseif (Get-Command "npx" -ErrorAction SilentlyContinue) {
    Write-Host "Vercel CLI not found globally. Trying via npx..."
    cmd /c "npx vercel"
}
else {
    Write-Host "❌ Vercel CLI tools not found."
    Write-Host "Please manually run the following in your terminal:"
    Write-Host "  npm install -g vercel"
    Write-Host "  vercel"
}

Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
