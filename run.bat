@echo off
setlocal
pushd "%~dp0"
python -m src.%*
set "result=%errorlevel%"
popd
exit /b %result%
