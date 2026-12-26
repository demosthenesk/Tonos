@echo off
rem Opens Tonos with a console and keeps what it prints in Tonos-log.txt. Send that file if Tonos does not start.
set HERE=%~dp0
if "%HERE:~0,2%"=="\\" (
  echo Tonos is in a shared or network folder. Copy the whole folder to drive C: and open it from there.
  pause
  exit /b 1
)
cd /d "%~dp0"
if not exist "_internal\python38.dll" if not exist "python34.dll" (
  echo The Tonos folder is incomplete. Extract the whole zip first, then try again.
  pause
  exit /b 1
)
ver > Tonos-log.txt
echo Processor: %PROCESSOR_ARCHITECTURE% %PROCESSOR_ARCHITEW6432% >> Tonos-log.txt
Tonos-debug.exe %* >> Tonos-log.txt 2>&1
echo Exit code: %errorlevel% >> Tonos-log.txt
type Tonos-log.txt
if "%~1"=="" pause
