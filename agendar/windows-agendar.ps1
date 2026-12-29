# Cria a tarefa no Agendador de Tarefas do Windows para rodar o agente de segunda a sexta, às 7h.
# Rode no PowerShell, dentro da pasta do agente:  powershell -ExecutionPolicy Bypass -File .\agendar\windows-agendar.ps1
$pasta = Split-Path -Parent $PSScriptRoot
$python = Join-Path $pasta ".venv\Scripts\python.exe"
$script = Join-Path $pasta "scripts\plano_do_dia.py"
if (-not (Test-Path $python)) { Write-Host "Pasta .venv não encontrada. Faça a instalação do README primeiro."; exit 1 }
$acao = New-ScheduledTaskAction -Execute $python -Argument "`"$script`"" -WorkingDirectory $pasta
$gatilho = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday,Tuesday,Wednesday,Thursday,Friday -At 07:00
Register-ScheduledTask -TaskName "Agente Forex da Manha" -Action $acao -Trigger $gatilho -Description "Plano do dia de Forex as 7h" -Force | Out-Null
Write-Host "Pronto: o agente vai rodar de segunda a sexta, as 7h. O computador precisa estar ligado."
