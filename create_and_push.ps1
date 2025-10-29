# PowerShell script to create GitHub repo and push
# Run this script after you've set your GitHub Personal Access Token

# You need a GitHub Personal Access Token with 'repo' scope
# Get one at: https://github.com/settings/tokens/new
# Then run: $env:GITHUB_TOKEN = "your_token_here"
# Then run this script: .\create_and_push.ps1

if (-not $env:GITHUB_TOKEN) {
    Write-Host "ERROR: Please set your GitHub token first:" -ForegroundColor Red
    Write-Host '  $env:GITHUB_TOKEN = "your_token_here"' -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Get a token at: https://github.com/settings/tokens/new" -ForegroundColor Cyan
    Write-Host "Required scope: 'repo'" -ForegroundColor Cyan
    exit 1
}

Write-Host "Creating repository sandeepreddy1606/AI_COURSE_BUILDER..." -ForegroundColor Cyan

$headers = @{
    "Authorization" = "token $env:GITHUB_TOKEN"
    "Accept" = "application/vnd.github+json"
    "User-Agent" = "PowerShell"
}

$body = @{
    name = "AI_COURSE_BUILDER"
    description = "AI-powered course generator with Gemini and YouTube integration"
    private = $false
    has_issues = $true
    has_projects = $true
    has_wiki = $true
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Method Post -Uri "https://api.github.com/user/repos" `
        -Headers $headers `
        -Body $body `
        -ContentType "application/json"
    
    Write-Host "✓ Repository created successfully!" -ForegroundColor Green
    Write-Host "  URL: $($response.html_url)" -ForegroundColor Cyan
    
    # Add remote
    Write-Host ""
    Write-Host "Adding remote origin..." -ForegroundColor Cyan
    git remote add origin "https://github.com/sandeepreddy1606/AI_COURSE_BUILDER.git"
    
    # Push
    Write-Host ""
    Write-Host "Pushing to GitHub..." -ForegroundColor Cyan
    git push -u origin main
    
    Write-Host ""
    Write-Host "✓ All done! Your repository is live at:" -ForegroundColor Green
    Write-Host "  $($response.html_url)" -ForegroundColor Cyan
    
} catch {
    $statusCode = $_.Exception.Response.StatusCode.value__
    if ($statusCode -eq 401) {
        Write-Host "ERROR: Authentication failed. Check your token." -ForegroundColor Red
    } elseif ($statusCode -eq 422) {
        Write-Host "Repository may already exist. Trying to push anyway..." -ForegroundColor Yellow
        git remote add origin "https://github.com/sandeepreddy1606/AI_COURSE_BUILDER.git" 2>$null
        git push -u origin main
    } else {
        Write-Host "ERROR: $($_.Exception.Message)" -ForegroundColor Red
        Write-Host $_.Exception.Response -ForegroundColor Red
    }
}
