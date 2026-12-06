@echo off
title DriveSafe - Laravel Web Server
cd /d "%~dp0laravel"
echo ========================================================
echo   DriveSafe DMS - Laravel Web Application (Port 8000)
echo ========================================================
echo Akses Web: http://127.0.0.1:8000
echo Akun Login:
echo   - Administrator: admin / admin123
echo   - Driver Utama : apri  / driver123
echo ========================================================
powershell -NoProfile -Command "$ready = $false; try { $c = [System.Net.Sockets.TcpClient]::new('127.0.0.1', 3306); $c.Close(); $ready = $true } catch {}; if (-not $ready) { $mysqld = Get-ChildItem 'C:\laragon\bin\mysql\*\bin\mysqld.exe' -ErrorAction SilentlyContinue | Select-Object -First 1; if ($mysqld) { $ini = Join-Path $mysqld.Directory.Parent.FullName 'my.ini'; Start-Process -FilePath $mysqld.FullName -ArgumentList ('--defaults-file=' + $ini) -WindowStyle Hidden; for ($i=0; $i -lt 20; $i++) { Start-Sleep -Milliseconds 500; try { $c = [System.Net.Sockets.TcpClient]::new('127.0.0.1', 3306); $c.Close(); break } catch {} } } }"
php artisan serve --host=127.0.0.1 --port=8000
pause
