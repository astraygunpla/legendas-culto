$ErrorActionPreference = 'Stop'
Set-Location "$PSScriptRoot\.."
$setup = (Get-Item dist\*.exe).FullName
$dir = "$env:RUNNER_TEMP\Teste Legendas"
$install = Start-Process $setup -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /DIR=`"$dir`"" -PassThru -Wait
if ($install.ExitCode) { throw "Erro de instalação $($install.ExitCode)" }
$env:PATH = "$env:SystemRoot\system32;$env:SystemRoot"
$env:LOCALAPPDATA = "$env:RUNNER_TEMP\Perfil"
$exe = "$dir\LegendasDoCulto.exe"
$test = Start-Process $exe -ArgumentList '--teste' -PassThru
if (!$test.WaitForExit(420000)) { $test.Kill(); throw 'Tempo esgotado no teste' }
Get-Content "$dir\teste.log" -Tail 35
if ($test.ExitCode) { throw "Falha no aplicativo $($test.ExitCode)" }
$app = Start-Process $exe -PassThru
try {
    for ($n=0; $n -lt 60; $n++) {
        Start-Sleep -Seconds 1
        $app.Refresh()
        if ($app.HasExited) { throw 'O aplicativo fechou antes de abrir o painel' }
        if ($app.MainWindowTitle -like 'Legendas do culto*Português*') {
            Write-Host "Painel aberto: $($app.MainWindowTitle)"
            break
        }
    }
    if ($n -eq 60) { throw "Painel não encontrado: $($app.MainWindowTitle)" }
} finally {
    if (!$app.HasExited) { $app.Kill() }
}
