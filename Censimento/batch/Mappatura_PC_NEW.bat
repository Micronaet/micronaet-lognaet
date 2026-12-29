@echo off
setlocal

set "SERVER_SHARE=\\192.168.21.2\Ufficio\Micronaet"
set "LOG_DIR=%SERVER_SHARE%\PC"
set "LOG_FILE=%LOG_DIR%\Stato_%COMPUTERNAME%.txt"

if not exist "%SERVER_SHARE%" (
    echo ERRORE: Share non raggiungibile: %SERVER_SHARE%
    exit /b 1
)

if not exist "%LOG_DIR%" mkdir "%LOG_DIR%" 2>nul

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ErrorActionPreference='Continue';" ^
  "$out = @();" ^
  "$out += '=== INVENTARIO PC ===';" ^
  "$out += 'Computer: ' + $env:COMPUTERNAME + ' | Utente: ' + $env:USERNAME + ' | Data: ' + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss');" ^
  "$os = Get-CimInstance Win32_OperatingSystem;" ^
  "$cs = Get-CimInstance Win32_ComputerSystem;" ^
  "$out += ('OS: {0} ({1}) | RAM Totale GB: {2} | RAM Libera GB: {3}' -f $os.Caption, $os.BuildNumber, [math]::Round($cs.TotalPhysicalMemory/1GB,2), [math]::Round($os.FreePhysicalMemory*1KB/1GB,2));" ^
  "$out += ''; $out += '--- DISCHI ---';" ^
  "$out += (Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' | Select-Object DeviceID, @{n='SizeGB';e={[math]::Round($_.Size/1GB,2)}}, @{n='FreeGB';e={[math]::Round($_.FreeSpace/1GB,2)}} | Format-Table -AutoSize | Out-String);" ^
  "$out += '--- LICENZA WINDOWS ---';" ^
  "$out += (Get-CimInstance SoftwareLicensingProduct | Where-Object { $_.PartialProductKey -and $_.ApplicationId -eq '55c92734-d682-4d71-983e-d6ec3f16059f' } | Select-Object Name, LicenseStatus, PartialProductKey | Format-Table -AutoSize | Out-String);" ^
  "$out += '--- IP ATTIVI ---';" ^
  "$out += (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' } | Select-Object InterfaceAlias, IPAddress | Format-Table -AutoSize | Out-String);" ^
  "$out | Out-File -FilePath '%LOG_FILE%' -Encoding UTF8"

if %ERRORLEVEL% NEQ 0 (
    echo ERRORE durante la raccolta o il salvataggio in "%LOG_FILE%".
    exit /b 1
)

echo Completato: %LOG_FILE%
endlocal

