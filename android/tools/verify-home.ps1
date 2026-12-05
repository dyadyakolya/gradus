$ErrorActionPreference = 'Continue'
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
$serial = 'emulator-5554'
$out = 'C:\ai\holywar\shots'
function Texts {
    & $adb -s $serial shell uiautomator dump /sdcard/ui.xml | Out-Null
    $raw = ((& $adb -s $serial shell cat /sdcard/ui.xml) -join '')
    if (-not $raw) { return '' }
    try { [xml]$doc = $raw } catch { return '' }
    return (($doc.SelectNodes('//node') | Where-Object { $_.text } | ForEach-Object { $_.text }) -join ' | ')
}

& $adb -s $serial install -r 'C:\ai\holywar\gradus-0.2.0-debug.apk' 2>&1 | Select-Object -Last 1
& $adb -s $serial shell pm clear com.example.holywar | Out-Null
& $adb -s $serial shell am start -n com.example.holywar/.MainActivity | Out-Null
Start-Sleep -Seconds 7

Write-Host ("1. home (без галки): " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\31-locked.png"

# тап по карточке ВЕЧЕР (координаты из разметки) — не должен сработать
& $adb -s $serial shell input tap 540 1064
Start-Sleep -Milliseconds 900
Write-Host ("2. после тапа по ВЕЧЕР без галки: " + (Texts))

# тап по "Темы" — тоже не должен сработать
& $adb -s $serial shell input tap 930 160
Start-Sleep -Milliseconds 900
Write-Host ("3. после тапа по Темы без галки: " + (Texts))

# ставим галку
& $adb -s $serial shell input tap 540 2090
Start-Sleep -Milliseconds 900
Write-Host ("4. после галки: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\32-unlocked.png"

# теперь ВЕЧЕР
& $adb -s $serial shell input tap 540 1064
Start-Sleep -Milliseconds 1200
Write-Host ("5. после ВЕЧЕР с галкой: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\33-phase.png"

& $adb -s $serial shell input tap 540 2200
Start-Sleep -Milliseconds 1200
Write-Host ("6. после Начать: " + (Texts))
& $adb -s $serial exec-out screencap -p > "$out\34-card.png"
