# SuN blog reply-commenters — daily 12:00 / 18:00 / 21:00
param(
    [string]$BlogRoot = ""
)

$TaskBase = "SuN_Blog_Reply"
$Hours = @(12, 18, 21)

if (-not $BlogRoot) {
    $oneDrive = "C:\Users\user\OneDrive\Desktop\blog"
    if (Test-Path (Join-Path $oneDrive "scripts\run_blog_reply.bat")) {
        $BlogRoot = $oneDrive
    } else {
        $BlogRoot = Split-Path $PSScriptRoot -Parent
    }
}

$Script = Join-Path $BlogRoot "scripts\run_blog_reply.bat"
$WorkingDir = Join-Path $BlogRoot "scripts"

if (-not (Test-Path $Script)) {
    Write-Error "Batch not found: $Script"
    exit 1
}

$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -WakeToRun

foreach ($h in $Hours) {
    $TaskName = "{0}_{1:D2}" -f $TaskBase, $h
    $existing = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    if ($existing) {
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    }
    $at = "{0:D2}:00" -f $h
    $Action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$Script`"" -WorkingDirectory $WorkingDir
    $Trigger = New-ScheduledTaskTrigger -Daily -At $at
    Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Settings $Settings `
        -Description "SuN blog: reply-commenters at $at (draft replies only, no publish)" | Out-Null
    Write-Host "OK: $TaskName @ $at daily"
}

Write-Host "Blog root: $BlogRoot"
Get-ScheduledTask | Where-Object { $_.TaskName -like "$TaskBase*" } |
    Select-Object TaskName, State |
    Format-Table -AutoSize
