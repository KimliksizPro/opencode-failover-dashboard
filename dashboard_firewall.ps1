# OpenCode Dashboard icin LAN erisim kurali (TCP 8089).
# Yonetici haklariyla calistirir; gerekirse UAC onayi cikar.
$ruleName = "OpenCode Dashboard 8089"

$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
    [Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Start-Process powershell -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`"" -Verb RunAs
    exit
}

$existing = Get-NetFirewallRule -DisplayName $ruleName -ErrorAction SilentlyContinue
if ($existing) {
    Write-Host "Kural zaten var: $ruleName"
} else {
    New-NetFirewallRule -DisplayName $ruleName -Direction Inbound -LocalPort 8089 -Protocol TCP -Action Allow -Profile Private | Out-Null
    Write-Host "Guvenlik duvari kurali eklendi: $ruleName (TCP 8089, Private)"
}

Get-NetFirewallRule -DisplayName $ruleName | Select-Object DisplayName, Enabled, Direction, Action, Profile | Format-Table -AutoSize

$ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object {
    $_.IPAddress -ne '127.0.0.1' -and $_.PrefixOrigin -ne 'WellKnown'
} | Select-Object -First 1).IPAddress
if ($ip) {
    Write-Host ""
    Write-Host "Telefondan acilacak adres: http://$ip`:8089"
}

Write-Host ""
Read-Host "Kapatmak icin Enter'a basin"
