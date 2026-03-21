# Claude Code - PATH 자동 추가 스크립트
# PowerShell을 관리자 권한 없이 실행 가능

$claudePath = "$env:USERPROFILE\.local\bin"

# 현재 PATH 확인
$currentPath = [Environment]::GetEnvironmentVariable("Path", "User")

if ($currentPath -like "*$claudePath*") {
    Write-Host "이미 PATH에 추가되어 있습니다: $claudePath" -ForegroundColor Yellow
} else {
    # PATH에 추가
    [Environment]::SetEnvironmentVariable("Path", "$currentPath;$claudePath", "User")
    Write-Host "PATH에 성공적으로 추가했습니다: $claudePath" -ForegroundColor Green
    Write-Host ""
    Write-Host "터미널을 새로 열고 'claude --help' 를 실행하세요." -ForegroundColor Cyan
}
