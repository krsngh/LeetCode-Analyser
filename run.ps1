$workspace = Split-Path -Parent $MyInvocation.MyCommand.Path
$pythonExe = "C:\Program Files\Blender Foundation\Blender 4.4\4.4\python\bin\python.exe"
$depsPath = Join-Path $workspace "pydeps"

if (-not (Test-Path $pythonExe)) {
    Write-Error "Python runtime not found at: $pythonExe"
    exit 1
}

$env:PYTHONPATH = $depsPath
Set-Location $workspace
& $pythonExe server.py
