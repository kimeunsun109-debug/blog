# SuN blog weekly cleanup — every Sunday 08:00
param(
    [string]$BlogRoot = ""
)

$TaskName = "SuN_Blog_Weekly_Cleanup"

if (-not $BlogRoot) {
    $oneDrive = "C:\Users\user\OneDrive\Desktop\blog"
    if (Test-Path (Join-Path $oneDrive "scripts\run_blog_weekly_cleanup.bat")) {
        $BlogRoot = $oneDrive
    } else {
        $BlogRoot = Split-Path $PSScriptRoot -Parent
    }
}

$Script = Join-Path $BlogRoot "scripts\run_blog_weekly_cleanup.bat"
$WorkingDir = Join-Path $BlogRoot "scripts"

if (-not (Test-Path $Script)) {
    Write-Error "Batch not found: $Script"
    exit 1
}

$existing = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($existing) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
}

$Action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$Script`"" -WorkingDirectory $WorkingDir
$Trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At "08:00"
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Settings $Settings -Description "SuN blog: delete posts/images/logs older than 7 days"

Write-Host "OK: $TaskName registered for Sunday 08:00 weekly"
Write-Host "Blog root: $BlogRoot"
Get-ScheduledTask -TaskName $TaskName | Select-Object TaskName, State
