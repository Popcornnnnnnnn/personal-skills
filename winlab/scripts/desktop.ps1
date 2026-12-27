$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$dir = "$env:USERPROFILE\WinLab\work\winlab-active\$id"
$name = "WinLab-$id"
if (!(Test-Path "$dir\test.pyz") -or (Test-Path "$dir\work")) { throw 'Invalid job' }
if (!(Get-Process explorer -ErrorAction SilentlyContinue)) { throw 'No interactive desktop' }
[IO.File]::Move("$dir\test.pyz", "$dir\run.pyz")
$user = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$owner = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
$task = New-ScheduledTaskAction -Execute "$env:USERPROFILE\WinLab\tools\python\pythonw.exe" -Argument "-I `"$dir\run.pyz`"" -WorkingDirectory $dir
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName $name -Principal $owner -Action $task -Settings $settings | Out-Null
try {
    Start-ScheduledTask -TaskName $name
    do {
        Start-Sleep 2
        $state = (Get-ScheduledTask -TaskName $name).State
    } while ($state -in 'Running','Queued')
    if (!(Test-Path "$dir\exit")) { throw "Incomplete job, Task Scheduler result $((Get-ScheduledTaskInfo -TaskName $name).LastTaskResult)" }
} finally {
    Unregister-ScheduledTask -TaskName $name -Confirm:$false
}
