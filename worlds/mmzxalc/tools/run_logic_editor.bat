@echo off
rem Starts the visual logic editor and opens http://127.0.0.1:8765/ in the browser.
rem Close this window or press Ctrl+C to stop the server.
rem Uses the .venv of the Archipelago checkout when there is one, else the python on the PATH.
rem The room renders are read from tools\logic_editor\local\renders (see tools\logic_editor\README.md).
cd /d "%~dp0.."
set PY=python
if exist "%~dp0..\..\..\.venv\Scripts\python.exe" set PY="%~dp0..\..\..\.venv\Scripts\python.exe"
echo Logic editor: http://127.0.0.1:8765/  ^(close this window to stop^)
%PY% tools\logic_editor\serve.py --port 8765
pause
