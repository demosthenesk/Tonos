@echo off
rem Builds ..\Releases\<version>\Tonos-<version>-win-x64-portable.zip or, with the argument x86, ...-win-x86-portable.zip.
rem Needs 64-bit (or, for x86, 32-bit) Python 3.8 with the py launcher, and internet access. Nothing is installed system-wide.
rem Python 3.8 and Qt 5 are used so that the package also runs on Windows 7.
setlocal
cd /d "%~dp0.."
set ARCH=%~1
if "%ARCH%"=="" set ARCH=x64
set PYSEL=
if "%ARCH%"=="x64" set PYSEL=-3.8-64
if "%ARCH%"=="x86" set PYSEL=-3.8-32
if "%PYSEL%"=="" (
  echo Usage: build_windows.bat [x64 or x86]
  exit /b 1
)
set WORK=build\windows-%ARCH%
if not exist %WORK%\venv\Scripts\python.exe py %PYSEL% -m venv %WORK%\venv || exit /b 1
set PY=%WORK%\venv\Scripts\python.exe
%PY% -m pip install -q -r requirements-windows.txt pytest pyinstaller==6.22.3 || exit /b 1
for /f %%v in ('%PY% -c "import tonos; print(tonos.VERSION)"') do set VERSION=%%v
set NAME=Tonos-%VERSION%-win-%ARCH%-portable
set OUT=..\Releases\%VERSION%
if exist "%OUT%\%NAME%.zip" (
  echo Already exists: %OUT%\%NAME%.zip
  exit /b 1
)
%PY% -m pytest -q -p no:cacheprovider tests || exit /b 1
%PY% packaging\make_icons.py || exit /b 1
%PY% packaging\get_ucrt.py %ARCH% %WORK%\ucrt || exit /b 1
set TONOS_UCRT=%CD%\%WORK%\ucrt
%PY% -m PyInstaller --noconfirm --distpath %WORK%\dist --workpath %WORK%\pyi packaging\tonos.spec || exit /b 1
%PY% packaging\check_arch.py %WORK%\dist\Tonos\Tonos.exe win-%ARCH% || exit /b 1
%PY% packaging\check_dlls.py %WORK%\dist\Tonos win-%ARCH% || exit /b 1
%PY% packaging\make_zip.py %WORK%\dist\Tonos %WORK%\%NAME%.zip || exit /b 1
rem A windowed program does not block the console: start /wait returns its exit code.
start "" /wait "%WORK%\dist\Tonos\Tonos.exe" --self-test
if errorlevel 1 (echo Self-test failed & exit /b 1)
if not exist %OUT% mkdir %OUT%
move "%WORK%\%NAME%.zip" %OUT%\ || exit /b 1
%PY% packaging\checksums.py "%OUT%\%NAME%.zip"
