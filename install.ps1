[CmdletBinding(SupportsShouldProcess)]
param([string]$Destination)
$ErrorActionPreference = 'Stop'
$params = if ($Destination) { @('--target', $Destination) } else { @('--agent', 'codex') }
if (-not $PSCmdlet.ShouldProcess(($params -join ' '), 'Link local skills')) { $params += '--check' }
python -X utf8 (Join-Path $PSScriptRoot 'sync.py') @params
exit $LASTEXITCODE
