# alarma.ps1 (06-12-2026). Lo carga estado_mt5.ps1 justo antes de decidir el aviso.
# 1) Mas fallos: MT5 duplicado y MT5 cerrado de una cuenta viva (cuentas.csv con login real; el laboratorio no esta).
# 2) Ping a Healthchecks.io si existe hc_url.txt junto al script (una linea con la URL de ping). Sin ese archivo no hace nada.
if ($L | Where-Object { $_ -like '!!! ALERTA MT5 DUPLICADO*' }) { $fallos.Add('MT5 duplicado') }
$csvCuentas = Join-Path $dirInv 'cuentas.csv'
if (Test-Path $csvCuentas) {
    $vivos = @(Import-Csv $csvCuentas -Delimiter ';' | Where-Object { $_.login -and $_.login -ne 'pendiente' } | ForEach-Object { $_.terminal -split '\|' } | Select-Object -Unique)
    foreach ($t in $terms) {
        if ($vivos -notcontains $t.Tag) { continue }
        $ab = [bool]($procs | Where-Object { $_.Path -and ((Split-Path $_.Path -Parent) -eq $t.Inst) })
        if (-not $ab) { $fallos.Add('MT5 cerrado: ' + $t.Tag) }
    }
}
if ($args -contains '-PruebaFallo') { $fallos.Add('PRUEBA de alarma (no es real)') }
$hcFile = Join-Path $PSScriptRoot 'hc_url.txt'
if (Test-Path $hcFile) {
    $hc = (Get-Content $hcFile | Select-Object -First 1).Trim()
    if ($fallos.Count -gt 0) { $txt = 'Revisa MT5: ' + ($fallos -join ', '); $url = $hc + '/fail' } else { $txt = 'OK'; $url = $hc }
    try { Invoke-RestMethod -Method Post -Uri $url -Body ([Text.Encoding]::UTF8.GetBytes($txt)) -ContentType 'text/plain; charset=utf-8' -TimeoutSec 20 | Out-Null } catch { }
}
