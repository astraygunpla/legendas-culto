$ErrorActionPreference = 'Stop'
Set-Location "$PSScriptRoot\.."
$py = python -c 'import sys; print(sys.base_prefix)'
$dest = (New-Item -Type Directory runtime).FullName
Copy-Item "$py\python3*.dll","$py\LICENSE.txt","$py\vcruntime*.dll" $dest
Copy-Item "$py\DLLs","$py\tcl" $dest -Recurse
robocopy "$py\Lib" "$dest\Lib" /E /XD "$py\Lib\site-packages" "$py\Lib\test" __pycache__ /NFL /NDL /NJH /NJS
if ($LASTEXITCODE -ge 8) { throw 'Falha ao copiar a biblioteca Python' }
python -m pip install --disable-pip-version-check --no-compile --only-binary=:all: --target "$dest\Lib\site-packages" -r requirements.txt
if ($LASTEXITCODE) { throw 'Falha ao instalar os pacotes' }
@('.', 'Lib', 'DLLs', 'Lib\site-packages') | Set-Content "$dest\python312._pth" -Encoding ascii
Copy-Item painel.py,motor.py,preparar.py,iniciar.py,testar.py,LEIA-ME.md,ESTUDO.md $dest

$vs = & "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
Import-Module "$vs\Common7\Tools\Microsoft.VisualStudio.DevShell.dll"
Enter-VsDevShell -VsInstallPath $vs -SkipAutomaticLocation -DevCmdArguments '-arch=x64 -host_arch=x64'
cl.exe /nologo /O2 /MD /I "$py\include" empacotar\legendas.c /Fe:runtime\LegendasDoCulto.exe /Fo:legendas.obj /link /SUBSYSTEM:WINDOWS "/LIBPATH:$py\libs" python312.lib
if ($LASTEXITCODE) { throw 'Erro de compilação' }
Copy-Item "$env:VCToolsRedistDir\x64\Microsoft.VC*.CRT\*.dll" $dest -Force
& "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe" /Qp empacotar\instalar.iss
if ($LASTEXITCODE) { throw 'Erro ao criar instalador' }
