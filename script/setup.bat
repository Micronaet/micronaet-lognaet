@echo off
echo Install script folder:
mkdir c:\script
xcopy \\192.168.21.2\Ufficio\micronaet\Lognaet\Script\*.* c:\script\ /y /d

rem call \\192.168.21.2\Ufficio\micronaet\Mappatura_PC.bat
rem call \\192.168.21.2\Ufficio\micronaet\Mappatura_PC_NEW.bat

pause
