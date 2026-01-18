Write-Host "Starting DeliverySetu Local Environment..."

# Function to start a process in a new window
function Start-Server {
    param($title, $cmd, $args)
    Write-Host "Starting $title..."
    try {
        Start-Process -FilePath $cmd -ArgumentList $args -NoNewWindow
    }
    catch {
        Write-Error "Failed to start $title. Error: $_"
    }
}

# 1. Start Backend (Port 8000)
# Using 'python -m uvicorn' is more reliable than 'uvicorn' directly
Write-Host "Attempting to start Backend on Port 8000..."
# We use cmd /c start so it hopefully opens a visible window for the user, 
# or at least runs reliably in background if -NoNewWindow is used.
# Let's try spawning detached processes.
Start-Process "python" -ArgumentList "-m uvicorn backend.api:app --reload --port 8000" -WindowStyle Minimized

# 2. Start Frontend (Port 3000)
Write-Host "Attempting to start Frontend on Port 3000..."
Start-Process "python" -ArgumentList "-m http.server 3000 --directory frontend" -WindowStyle Minimized

Write-Host ""
Write-Host "✅ Launch commands issued!"
Write-Host "Please wait ~5 seconds for servers to boot."
Write-Host "Backend API: http://localhost:8000/docs"
Write-Host "Frontend UI: http://localhost:3000"
Write-Host ""
Write-Host "If connection still fails, please run these commands manually in two SEPARATE terminals:"
Write-Host "1. python -m uvicorn backend.api:app --reload --port 8000"
Write-Host "2. python -m http.server 3000 --directory frontend"
