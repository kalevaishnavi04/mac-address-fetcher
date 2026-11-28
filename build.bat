@echo off
REM ============================================================
REM  MAC Address Fetcher - one-click build (Windows)
REM  Output : dist\MACAddressFetcher.exe
REM           installer_output\MACAddressFetcher_Setup.exe
REM  Needs  : Python 3.10+ in PATH, Inno Setup 6 or newer (https://jrsoftware.org/isdl.php)
REM ============================================================
setlocal
cd /d "%~dp0"

echo [1/4] Installing Python dependencies...
python -m pip install -r requirements.txt || goto :err

echo [2/4] Generating icon...
python assets\make_icon.py || goto :err

echo [3/4] Building MACAddressFetcher.exe with PyInstaller...
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name MACAddressFetcher ^
  --icon assets\app.ico ^
  --paths src ^
  --hidden-import websocket ^
  src\app.py || goto :err

echo [4/4] Building installer with Inno Setup...
set "ISCC="
for %%B in ("%ProgramFiles(x86)%" "%ProgramFiles%" "%LocalAppData%\Programs") do (
  for %%V in (7 6 5) do (
    if not defined ISCC if exist "%%~B\Inno Setup %%V\ISCC.exe" set "ISCC=%%~B\Inno Setup %%V\ISCC.exe"
  )
)
if not defined ISCC (
  for /f "delims=" %%I in ('where ISCC.exe 2^>nul') do if not defined ISCC set "ISCC=%%I"
)
if not defined ISCC (
  echo.
  echo Inno Setup compiler ^(ISCC.exe^) was not found.
  echo Install Inno Setup from https://jrsoftware.org/isdl.php and run build.bat again.
  echo If it is already installed, find ISCC.exe and run:  "PATH\TO\ISCC.exe" installer\setup.iss
  goto :err
)
echo Using: %ISCC%
"%ISCC%" installer\setup.iss || goto :err

echo.
echo DONE. Installer: installer_output\MACAddressFetcher_Setup.exe
exit /b 0

:err
echo.
echo BUILD FAILED. See messages above.
exit /b 1