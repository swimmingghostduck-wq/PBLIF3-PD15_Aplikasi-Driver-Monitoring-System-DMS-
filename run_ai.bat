@echo off
title DriveSafe - Python AI Vision Service
cd /d "%~dp0"
echo ========================================================
echo   DriveSafe DMS - Python AI Vision Service (Port 5000)
echo ========================================================
echo Service inferensi MediaPipe & Random Forest Classifier
echo Endpoint: http://127.0.0.1:5000
echo ========================================================
powershell -NoProfile -Command "$ready = $false; try { $c = [System.Net.Sockets.TcpClient]::new('127.0.0.1', 3306); $c.Close(); $ready = $true } catch {}; if (-not $ready) { $mysqld = Get-ChildItem 'C:\laragon\bin\mysql\*\bin\mysqld.exe' -ErrorAction SilentlyContinue | Select-Object -First 1; if ($mysqld) { $ini = Join-Path $mysqld.Directory.Parent.FullName 'my.ini'; Start-Process -FilePath $mysqld.FullName -ArgumentList ('--defaults-file=' + $ini) -WindowStyle Hidden; for ($i=0; $i -lt 20; $i++) { Start-Sleep -Milliseconds 500; try { $c = [System.Net.Sockets.TcpClient]::new('127.0.0.1', 3306); $c.Close(); break } catch {} } } }"
".\venv\Scripts\python.exe" run.py
pause

