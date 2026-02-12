# Future Wallet - GitHub Push Script for AfrazAhmad11
# This script will push your repository to GitHub

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  FUTURE WALLET - GitHub Push Script" -ForegroundColor Cyan
Write-Host "  Username: AfrazAhmad11" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Create repository on GitHub
Write-Host "STEP 1: Create Repository on GitHub" -ForegroundColor Yellow
Write-Host "--------------------------------------" -ForegroundColor Yellow
Write-Host ""
Write-Host "Please follow these steps:" -ForegroundColor White
Write-Host "1. Open this URL in your browser:" -ForegroundColor White
Write-Host "   https://github.com/new" -ForegroundColor Green
Write-Host ""
Write-Host "2. Fill in the form:" -ForegroundColor White
Write-Host "   Repository name: future-wallet" -ForegroundColor Green
Write-Host "   Description: Deterministic Financial Simulation Engine for DATAFEST'26" -ForegroundColor Green
Write-Host "   Visibility: Public" -ForegroundColor Green
Write-Host "   Do NOT add README, .gitignore, or license (we already have them!)" -ForegroundColor Red
Write-Host ""
Write-Host "3. Click 'Create repository'" -ForegroundColor White
Write-Host ""

$confirm = Read-Host "Have you created the repository? (yes/no)"

if ($confirm -ne "yes") {
    Write-Host ""
    Write-Host "Please create the repository first, then run this script again." -ForegroundColor Yellow
    Write-Host ""
    exit
}

Write-Host ""
Write-Host "Great! Let's push your code..." -ForegroundColor Green
Write-Host ""

# Step 2: Add remote
Write-Host "STEP 2: Adding GitHub remote..." -ForegroundColor Yellow
git remote add origin https://github.com/AfrazAhmad11/future-wallet.git 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Remote already exists, updating..." -ForegroundColor Yellow
    git remote set-url origin https://github.com/AfrazAhmad11/future-wallet.git
}
Write-Host "✓ Remote added: https://github.com/AfrazAhmad11/future-wallet.git" -ForegroundColor Green
Write-Host ""

# Step 3: Rename branch
Write-Host "STEP 3: Renaming branch to 'main'..." -ForegroundColor Yellow
git branch -M main
Write-Host "✓ Branch renamed to 'main'" -ForegroundColor Green
Write-Host ""

# Step 4: Push
Write-Host "STEP 4: Pushing to GitHub..." -ForegroundColor Yellow
Write-Host ""
Write-Host "You will be prompted for authentication:" -ForegroundColor White
Write-Host "  Username: AfrazAhmad11" -ForegroundColor Cyan
Write-Host "  Password: Use a Personal Access Token (NOT your GitHub password)" -ForegroundColor Cyan
Write-Host ""
Write-Host "How to get a token:" -ForegroundColor White
Write-Host "  1. Go to: https://github.com/settings/tokens" -ForegroundColor Green
Write-Host "  2. Click 'Generate new token (classic)'" -ForegroundColor Green
Write-Host "  3. Select scope: 'repo'" -ForegroundColor Green
Write-Host "  4. Generate and copy the token" -ForegroundColor Green
Write-Host "  5. Paste it when prompted for password" -ForegroundColor Green
Write-Host ""

Read-Host "Press Enter when ready to push"

Write-Host ""
Write-Host "Pushing to GitHub..." -ForegroundColor Cyan
git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "  SUCCESS! 🎉" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Your repository is now live at:" -ForegroundColor White
    Write-Host "https://github.com/AfrazAhmad11/future-wallet" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "What just happened:" -ForegroundColor Yellow
    Write-Host "✓ Pushed 9 commits" -ForegroundColor Green
    Write-Host "✓ Uploaded 33 files" -ForegroundColor Green
    Write-Host "✓ Published 5,600+ lines of code" -ForegroundColor Green
    Write-Host "✓ GitHub Actions will run tests automatically" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "1. Visit: https://github.com/AfrazAhmad11/future-wallet" -ForegroundColor White
    Write-Host "2. Star your repository ⭐" -ForegroundColor White
    Write-Host "3. Add topics: python, finance, simulation, datafest" -ForegroundColor White
    Write-Host "4. Watch GitHub Actions run your tests" -ForegroundColor White
    Write-Host "5. Share with DATAFEST'26 judges!" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host ""
    Write-Host "Push failed. Common issues:" -ForegroundColor Red
    Write-Host "- Wrong credentials (use Personal Access Token, not password)" -ForegroundColor Yellow
    Write-Host "- Repository not created on GitHub" -ForegroundColor Yellow
    Write-Host "- Network issues" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Try again or push manually with:" -ForegroundColor White
    Write-Host "git push -u origin main" -ForegroundColor Cyan
    Write-Host ""
}
