@echo off
setlocal

set "ROOT=%~dp0"
set "PACKAGE_NAME=SakuraSCPI"
set "OUTPUT_DIR=%ROOT%dist"
set "OUTPUT_ZIP=%OUTPUT_DIR%\%PACKAGE_NAME%.zip"
set "STAGE_DIR=%TEMP%\%PACKAGE_NAME%-package-%RANDOM%-%RANDOM%"
set "PACKAGE_DIR=%STAGE_DIR%\%PACKAGE_NAME%"
set "PACKAGE_OUTPUT=%OUTPUT_ZIP%"

if not exist "%OUTPUT_DIR%" (
    mkdir "%OUTPUT_DIR%"
    if errorlevel 1 goto :fail
)

mkdir "%PACKAGE_DIR%" >nul 2>&1
if errorlevel 1 goto :fail

for %%F in (README.md LICENSE config.json main.py SakuraSCPI.js SakuraSCPI.py template.txt) do (
    if not exist "%ROOT%%%F" (
        echo Missing required file: %%F
        goto :fail
    )
    copy /Y "%ROOT%%%F" "%PACKAGE_DIR%\" >nul
    if errorlevel 1 goto :fail
)

for %%D in (Comm Scpi Debug) do (
    if not exist "%ROOT%%%D\" (
        echo Missing required directory: %%D
        goto :fail
    )
    robocopy "%ROOT%%%D" "%PACKAGE_DIR%\%%D" *.py /S /R:1 /W:1 /NFL /NDL /NJH /NJS /NP >nul
    if errorlevel 8 goto :fail
)

pushd "%STAGE_DIR%" || goto :fail
powershell.exe -NoLogo -NoProfile -Command "$ErrorActionPreference = 'Stop'; Compress-Archive -Path * -DestinationPath $env:PACKAGE_OUTPUT -CompressionLevel Optimal -Force"
set "ZIP_EXIT=%ERRORLEVEL%"
popd
if not "%ZIP_EXIT%"=="0" goto :fail

rmdir /S /Q "%STAGE_DIR%" >nul 2>&1
echo Created "%OUTPUT_ZIP%"
exit /b 0

:fail
if exist "%STAGE_DIR%\" rmdir /S /Q "%STAGE_DIR%" >nul 2>&1
echo Packaging failed.
exit /b 1