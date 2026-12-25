@echo off
rem Showdown Registry Toolkit - one-click installer for Windows.
rem Double-click this file. No administrator rights needed.
setlocal
set "SRC=%~dp0"
if not exist "%SRC%src" set "SRC=%~dp0.."
set "DEST=%LOCALAPPDATA%\ShowdownRegistryToolkit"
echo Installing Showdown Registry Toolkit to %DEST%
if not exist "%SRC%runtime\python\python.exe" where python >nul 2>nul || where py >nul 2>nul || (
  echo Use the portable edition: Python/Tkinter/Node are embedded, nothing to install.
  pause
  exit /b 1
)
if not exist "%SRC%runtime\node\node.exe" where node >nul 2>nul || echo Warning: Node.js not found; use the portable edition ^(Node embedded^).
mkdir "%DEST%" 2>nul
xcopy /E /I /Y "%SRC%\src" "%DEST%\src" >nul
if exist "%SRC%runtime" xcopy /E /I /Y "%SRC%runtime" "%DEST%\runtime" >nul
if exist "%SRC%node_modules" xcopy /E /I /Y "%SRC%node_modules" "%DEST%\node_modules" >nul
if exist "%SRC%runtime" xcopy /E /I /Y "%SRC%runtime" "%DEST%\runtime" >nul
if exist "%SRC%node_modules" xcopy /E /I /Y "%SRC%node_modules" "%DEST%\node_modules" >nul
copy /Y "%SRC%\package.json" "%DEST%\package.json" >nul 2>nul
where npm >nul 2>nul && pushd "%DEST%" && call npm install --ignore-scripts --no-audit --no-fund >nul 2>nul & popd
mkdir "%DEST%\data" 2>nul
if not exist "%DEST%\data\usernames.txt" type nul > "%DEST%\data\usernames.txt"
> "%DEST%\Showdown Registry Toolkit.bat" echo @echo off
>> "%DEST%\Showdown Registry Toolkit.bat" echo cd /d "%DEST%\src"
>> "%DEST%\Showdown Registry Toolkit.bat" echo if exist "%DEST%\runtime\python\pythonw.exe" start "" "%DEST%\runtime\python\pythonw.exe" showdown_registry_app.py ^& exit
>> "%DEST%\Showdown Registry Toolkit.bat" echo if exist "%DEST%\runtime\python\pythonw.exe" start "" "%DEST%\runtime\python\pythonw.exe" showdown_registry_app.py ^& exit
>> "%DEST%\Showdown Registry Toolkit.bat" echo where python ^>nul 2^>nul ^&^& python showdown_registry_app.py ^|^| py showdown_registry_app.py
copy /Y "%DEST%\Showdown Registry Toolkit.bat" "%USERPROFILE%\Desktop\Showdown Registry Toolkit.bat" >nul
echo Done. Double-click "Showdown Registry Toolkit" on your Desktop.
pause
endlocal
