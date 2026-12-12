@echo off
rem Lanzador Windows para Ver las 206 aplicaciones del catálogo (delega en el .ps1 de esta carpeta)
setlocal
powershell -ExecutionPolicy Bypass -File "%~dp0sc-autoinst-fedo-c20.ps1" %*
exit /b %ERRORLEVEL%
