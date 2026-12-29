@echo off
setlocal

:: Configurazione
set "SERVER_SHARE=\\192.168.21.2\Ufficio\Micronaet"
set "LOG_DIR=%SERVER_SHARE%\PC"
set "COMPUTER_NAME=%COMPUTERNAME%"
set "USER_NAME=%USERNAME%"
set "TIMESTAMP=%DATE:/=-%_%TIME::=-%"
set "TIMESTAMP=%TIMESTAMP: =%"
set "TIMESTAMP=%TIMESTAMP:,=%"
set "LOG_FILE=%LOG_DIR%\Stato_%COMPUTER_NAME%_%TIMESTAMP%.txt"

:: ----------------------------------------------------
:: Verifica e creazione della cartella di destinazione
:: ----------------------------------------------------
echo.
echo Tentativo di accesso alla condivisione server: %SERVER_SHARE%...

if not exist "%SERVER_SHARE%" (
    echo ERRORE: La condivisione server "%SERVER_SHARE%" non e' raggiungibile.
    echo.
    pause
    goto :eof
)

echo Condivisione server raggiunta.
echo Creazione della cartella di log se non esiste: %LOG_DIR%
mkdir "%LOG_DIR%" 2>nul
echo.

:: ----------------------------------------------------
:: Inizio raccolta dati
:: ----------------------------------------------------
echo Inizio raccolta dati di sistema per %COMPUTER_NAME%...
echo Utente che esegue: %USER_NAME%
echo I dati verranno salvati in: %LOG_FILE%

:: Intestazione con il nome utente aggiunto
echo ======================================================= > "%LOG_FILE%"
echo Rapporto di Stato Sistema - %COMPUTER_NAME%             >> "%LOG_FILE%"
echo Utente Esecuzione: %USER_NAME%                          >> "%LOG_FILE%"
echo Data/Ora Esecuzione: %DATE% %TIME%                      >> "%LOG_FILE%"
echo ======================================================= >> "%LOG_FILE%"
echo.                                                        >> "%LOG_FILE%"

:: 1. Informazioni Generali di Sistema (OS, RAM, CPU, ecc.)
echo.                                                        >> "%LOG_FILE%"
echo ## INFORMAZIONI GENERALI DI SISTEMA (systeminfo)        >> "%LOG_FILE%"
echo ------------------------------------------------------- >> "%LOG_FILE%"
systeminfo | findstr /v /c:"Hotfix(s)" /c:"Aggiornamento rapido(i)" >> "%LOG_FILE%"
echo.                                                        >> "%LOG_FILE%"

:: 2. Stato del Disco (Spazio Libero/Totale)
echo.                                                        >> "%LOG_FILE%"
echo ## STATO DEL DISCO (wmic logicaldisk)                   >> "%LOG_FILE%"
echo ------------------------------------------------------- >> "%LOG_FILE%"
wmic logicaldisk get Caption,Size,Freespace /value           >> "%LOG_FILE%"
echo.                                                        >> "%LOG_FILE%"

:: 3. Stato della RAM (Memoria Fisica)
echo.                                                        >> "%LOG_FILE%"
echo ## STATO DELLA MEMORIA (wmic OS)                        >> "%LOG_FILE%"
echo ------------------------------------------------------- >> "%LOG_FILE%"
wmic OS get TotalVisibleMemorySize,FreePhysicalMemory /value >> "%LOG_FILE%"
echo.                                                        >> "%LOG_FILE%"

:: 4. Schede di Rete e Indirizzi IP
echo.                                                        >> "%LOG_FILE%"
echo ## INFORMAZIONI DI RETE (ipconfig)                      >> "%LOG_FILE%"
echo ------------------------------------------------------- >> "%LOG_FILE%"
ipconfig /all                                                >> "%LOG_FILE%"
echo.                                                        >> "%LOG_FILE%"

:: 5. Servizi in Esecuzione
echo.                                                        >> "%LOG_FILE%"
echo ## SERVIZI IN ESECUZIONE (tasklist)                     >> "%LOG_FILE%"
echo ------------------------------------------------------- >> "%LOG_FILE%"
tasklist /svc                                                >> "%LOG_FILE%"
echo.                                                        >> "%LOG_FILE%"

:: ----------------------------------------------------
:: Fine e cleanup
:: ----------------------------------------------------
echo Raccolta dati completata.
echo.
echo Il rapporto e' stato salvato con successo:
echo %LOG_FILE%

endlocal
pause
