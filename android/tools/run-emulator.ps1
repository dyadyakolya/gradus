# Запуск «Градуса» в эмуляторе.
#
# ВАЖНО: оконный режим с аппаратным ускорением (-gpu host) — рабочий и быстрый.
# Не заменять на swiftshader и не добавлять -no-window: пользователь работает
# с окном эмулятора напрямую и закрывает его сам.
#
# Использование:
#   pwsh -File run-emulator.ps1                # свежий старт, экран 18+
#   pwsh -File run-emulator.ps1 -KeepData      # не очищать данные приложения

param(
    [switch]$KeepData,
    [string]$Apk = ""
)

$ErrorActionPreference = 'Continue'
$sdk = "$env:LOCALAPPDATA\Android\Sdk"
$adb = "$sdk\platform-tools\adb.exe"
$emu = "$sdk\emulator\emulator.exe"
$serial = 'emulator-5554'
$avd = 'Medium_Phone_API_36.1'

if (-not $Apk) {
    $Apk = Get-ChildItem 'C:\ai\holywar\gradus-*-debug.apk' |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1 -ExpandProperty FullName
}
Write-Host "APK: $Apk"

Get-Process -Name emulator, qemu-system-x86_64 -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 4
& $adb kill-server | Out-Null
Start-Sleep -Seconds 1

$p = Start-Process -FilePath $emu -ArgumentList @(
    '-avd', $avd,
    '-no-boot-anim',
    '-gpu', 'host',
    '-memory', '3072',
    '-cores', '4',
    '-no-snapshot-load'
) -PassThru
Write-Host "emulator pid=$($p.Id)"

& $adb -s $serial wait-for-device | Out-Null
for ($i = 0; $i -lt 100; $i++) {
    $b = ((& $adb -s $serial shell getprop sys.boot_completed 2>$null) -join '').Trim()
    if ($b -eq '1') { break }
    Start-Sleep -Seconds 3
}
Write-Host "booted"
& $adb -s $serial shell settings put global hide_error_dialogs 1 | Out-Null
Start-Sleep -Seconds 4

& $adb -s $serial install -r $Apk 2>&1 | Select-Object -Last 1
if (-not $KeepData) { & $adb -s $serial shell pm clear com.example.holywar | Out-Null }
& $adb -s $serial shell am start -n com.example.holywar/.MainActivity | Out-Null
Start-Sleep -Seconds 6

$proc = Get-Process | Where-Object { $_.MainWindowTitle -like '*Android Emulator*' } | Select-Object -First 1
if ($proc) {
    Write-Host "window: '$($proc.MainWindowTitle)'"
    try { (New-Object -ComObject WScript.Shell).AppActivate($proc.Id) | Out-Null } catch { }
} else {
    Write-Host "window not found"
}
