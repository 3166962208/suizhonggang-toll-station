@echo off
setlocal
cd /d "%~dp0.."
if not defined PORT set PORT=18766
echo Starting local T41 viewer on http://127.0.0.1:%PORT%/deliverables/T41_R14_viewer.html
echo Keep this window open while using the viewer. Press Ctrl+C to stop.
node "%~dp0serve_viewer.js"
endlocal