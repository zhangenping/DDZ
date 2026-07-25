# Deploy image + compose to 112.124.66.35
param(
  [string]$HostAddr = "112.124.66.35",
  [string]$User = "root",
  [string]$RemoteDir = "/opt/ddz"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot\..

Write-Host "==> build image"
docker compose build
docker tag server-ddz-server:latest ddz-server:latest 2>$null
docker tag ddz-server-ddz-server:latest ddz-server:latest 2>$null
# compose project name varies — find built image
$img = docker images --format "{{.Repository}}:{{.Tag}}" | Select-String "ddz-server" | Select-Object -First 1
if (-not $img) { throw "ddz-server image not found" }
Write-Host "using $img"
docker tag "$($img.Line)" ddz-server:latest

Write-Host "==> save tar"
docker save ddz-server:latest -o ddz-server.tar

Write-Host "==> scp to ${User}@${HostAddr}"
ssh "${User}@${HostAddr}" "mkdir -p $RemoteDir/backups"
scp .\ddz-server.tar .\docker-compose.prod.yml "${User}@${HostAddr}:${RemoteDir}/"
scp .\scripts\remote-up.sh "${User}@${HostAddr}:${RemoteDir}/"

Write-Host "==> remote up"
ssh "${User}@${HostAddr}" "cd $RemoteDir; chmod +x remote-up.sh; ./remote-up.sh"

Write-Host "DONE. Health: http://${HostAddr}:9000/health"
Write-Host "WS:     ws://${HostAddr}:9000/ddz"
