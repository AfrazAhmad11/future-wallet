# Future Wallet - GitHub Push Script
# Run this script to push your code to GitHub

Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "  Future Wallet - GitHub Setup" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Get GitHub username
$username = Read-Host "Enter your GitHub username"

if ([string]::IsNullOrWhiteSpace($username)) {
    Write-Host "❌ Username cannot be empty!" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "📝 Summary:" -ForegroundColor Yellow
Write-Host "   Repository: https://github.com/$username/future-wallet" -ForegroundColor White
Write-Host ""

$confirm = Read-Host "Have you created the repository on GitHub? (y/n)"

if ($confirm -ne "y" -and $confirm -ne "Y") {
    Write-Host ""
    Write-Host "⚠️  Please create the repository first:" -ForegroundColor Yellow
    Write-Host "   1. Go to: https://github.com/new" -ForegroundColor White
    Write-Host "   2. Name: future-wallet" -ForegroundColor White
    Write-Host "   3. Make it Public" -ForegroundColor White
    Write-Host "   4. DO NOT add README, .gitignore, or license" -ForegroundColor White
    Write-Host "   5. Run this script again!" -ForegroundColor White
    Write-Host ""
    exit 0
}

Write-Host ""
Write-Host "🚀 Pushing to GitHub..." -ForegroundColor Green
Write-Host ""

try {
    # Check if remote exists
    $remoteExists = git remote get-url origin 2>$null
    if ($remoteExists) {
        Write-Host "📌 Remote 'origin' already exists, removing..." -ForegroundColor Yellow
        git remote remove origin
    }

    # Add remote
    Write-Host "🔗 Adding remote..." -ForegroundColor Cyan
    git remote add origin "https://github.com/$username/future-wallet.git"
    
    # Rename branch to main
    Write-Host "🌿 Renaming branch to main..." -ForegroundColor Cyan
    git branch -M main
    
    # Push
    Write-Host "⬆️  Pushing to GitHub..." -ForegroundColor Cyan
    Write-Host ""
    git push -u origin main
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "================================" -ForegroundColor Green
        Write-Host "  ✅ SUCCESS!" -ForegroundColor Green
        Write-Host "================================" -ForegroundColor Green
        Write-Host ""
        Write-Host "Your repository is live at:" -ForegroundColor Green
        Write-Host "https://github.com/$username/future-wallet" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Next steps:" -ForegroundColor Yellow
        Write-Host "  1. Visit your repository" -ForegroundColor White
        Write-Host "  2. Update README badges (optional)" -ForegroundColor White
        Write-Host "  3. Star your repo ⭐" -ForegroundColor White
        Write-Host "  4. Share with DATAFEST'26!" -ForegroundColor White
        Write-Host ""
        
        # Update README with username
        $updateReadme = Read-Host "Update README badges with your username? (y/n)"
        if ($updateReadme -eq "y" -or $updateReadme -eq "Y") {
            Write-Host ""
            Write-Host "📝 Updating README..." -ForegroundColor Cyan
            
            # Update README_GITHUB.md
            (Get-Content README_GITHUB.md) -replace 'YOUR_USERNAME', $username | Set-Content README_GITHUB.md
            
            git add README_GITHUB.md
            git commit -m "Update README badges with correct username"
            git push
            
            Write-Host "✅ README updated and pushed!" -ForegroundColor Green
        }
        
        Write-Host ""
        Write-Host "🎉 All done! Happy coding!" -ForegroundColor Magenta
        Write-Host ""
        
    } else {
        Write-Host ""
        Write-Host "❌ Push failed!" -ForegroundColor Red
        Write-Host ""
        Write-Host "Common issues:" -ForegroundColor Yellow
        Write-Host "  • Repository doesn't exist on GitHub" -ForegroundColor White
        Write-Host "  • Authentication failed (use Personal Access Token)" -ForegroundColor White
        Write-Host "  • Username is incorrect" -ForegroundColor White
        Write-Host ""
        Write-Host "See setup_github.md for detailed troubleshooting" -ForegroundColor Cyan
        Write-Host ""
    }
    
} catch {
    Write-Host ""
    Write-Host "❌ Error: $_" -ForegroundColor Red
    Write-Host ""
    exit 1
}
