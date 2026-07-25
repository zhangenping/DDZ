# Upload source and build on 112.124.66.35 (avoids shipping huge tar when Hub is slow locally)
param(
  [string]$HostAddr = "112.124.66.35",
  [string]$User = "root",
  [string]$RemoteDir = "/opt/ddz"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot\..

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$tar = Join-Path $env:TEMP "ddz-server-src-$stamp.tar.gz"

Write-Host "==> pack source (no node_modules)"
if (Test-Path $tar) { Remove-Item $tar -Force }
# Prefer tar.exe (Windows 10+)
& tar.exe -czf $tar `
  --exclude=node_modules `
  --exclude=dist `
  --exclude=.git `
  --exclude=ddz-server.tar `
  --exclude=*.tar `
  --exclude=*.tar.gz `
  package.json package-lock.json tsconfig.json Dockerfile `
  docker-compose.yml docker-compose.prod.yml `
  prisma src scripts

Write-Host "==> upload to ${User}@${HostAddr}:${RemoteDir}"
ssh "${User}@${HostAddr}" "mkdir -p $RemoteDir/backups $RemoteDir/srcbuild"
scp $tar "${User}@${HostAddr}:${RemoteDir}/srcbuild/ddz-src.tar.gz"
scp .\scripts\remote-build-up.sh "${User}@${HostAddr}:${RemoteDir}/remote-build-up.sh"

Write-Host "==> remote build + up"
ssh "${User}@${HostAddr}" "cd $RemoteDir; chmod +x remote-build-up.sh; ./remote-build-up.sh"

Write-Host "DONE. Health: http://${HostAddr}:9000/health"
Write-Host "WS:     ws://${HostAddr}:9000/ddz"
