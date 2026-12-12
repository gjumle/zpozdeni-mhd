# Zaregistruje v Plánovači úloh Windows denní stahování archivu KORDIS.
# Použití:  .\planovac.ps1 -Data "\\NAS\data\zpozdeni-mhd\data"
param(
    [Parameter(Mandatory = $true)][string]$Data,
    [string]$Cas = "07:30",
    [string]$Nazev = "zpozdeni-mhd"
)

$skript = Join-Path $PSScriptRoot "stahni_archiv.py"
$python = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $python) { $python = (Get-Command python.exe -ErrorAction Stop).Source }

$akce = New-ScheduledTaskAction -Execute $python -Argument "`"$skript`" --data `"$Data`" --gtfs" -WorkingDirectory $PSScriptRoot
$spoustece = @(
    (New-ScheduledTaskTrigger -Daily -At $Cas),
    (New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME")
)
$nastaveni = New-ScheduledTaskSettingsSet -StartWhenAvailable -RunOnlyIfNetworkAvailable `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Hours 1) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 30)

Register-ScheduledTask -TaskName $Nazev -Action $akce -Trigger $spoustece -Settings $nastaveni `
    -Description "Stahuje denní archiv poloh vozidel KORDIS (github.com/gjumle/zpozdeni-mhd)" -Force | Out-Null
Write-Host "Úloha '$Nazev' zaregistrována: denně v $Cas a při přihlášení, data do $Data"
