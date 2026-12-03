# Replica nocturna de las cuentas reales en el MT5 de LABORATORIO (C:\MT5_Lab), nunca en el de una cuenta.
# Para cada fila de inventario\cuentas.csv con login: mismo EA (fuente de yes-lab ea/vivo), mismo .set, mismo simbolo,
# Strategy Tester con ticks reales de los ultimos $Dias dias. Deja en replica\ un CSV por cuenta, EA y simbolo
# (<login>_<ea>_<simbolo>.csv) y periodo.txt; yes-lab metodo/replica_diaria.py los cruza con los CSV reales.
# Solo lee y escribe en C:\MT5_Lab y en esta carpeta; en Common\Files solo mueve los CSV del tester (sin n.o de cuenta).
param([int]$Dias = 45)
$ErrorActionPreference = 'Stop'
$lab = 'C:\MT5_Lab'
$dirInv = Join-Path $PSScriptRoot 'inventario'
$dst = Join-Path $PSScriptRoot 'replica'
$common = Join-Path $env:APPDATA 'MetaQuotes\Terminal\Common\Files'
New-Item -ItemType Directory -Force -Path $dst, (Join-Path $dst 'viejos') | Out-Null
$txt = Join-Path $dst 'replica_lab.txt'
$L = New-Object System.Collections.Generic.List[string]
function Fin($msg) { $L.Add($msg); $L | Set-Content -Path $txt -Encoding UTF8; exit }
$L.Add("replica: " + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + " (hora local)")

# 1. Seguridad: solo el laboratorio, y solo si esta cerrado (abrirlo dos veces es lo que duplico ordenes el 03-12)
if (-not (Test-Path "$lab\terminal64.exe")) { Fin "NO SE LANZA: no existe $lab\terminal64.exe" }
if (Get-Process terminal64 -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq "$lab\terminal64.exe" }) { Fin "NO SE LANZA: el MT5 de laboratorio esta abierto; cierralo y se hara la proxima noche" }
$srv = $null
Get-ChildItem "$lab\Logs" -Filter *.log | Where-Object { $_.Name -match '^\d{8}\.log$' } | Sort-Object Name | ForEach-Object {
    $a = Get-Content $_.FullName -Encoding Unicode | Select-String "authorized on (\S+)" | Select-Object -Last 1
    if ($a) { $srv = $a.Matches[0].Groups[1].Value } }
if ($srv -notmatch '^FTMO') { Fin "NO SE LANZA: el laboratorio esta conectado a '$srv'; hace falta una cuenta de prueba de FTMO (servidor FTMO-Demo) para tener sus simbolos y precios" }
$L.Add("laboratorio conectado a $srv")

# 2. EAs: fuente de yes-lab compilada en el laboratorio (MQL5\Experts\yeslab)
$cuentas = @(Import-Csv (Join-Path $dirInv 'cuentas.csv') -Delimiter ';' | Where-Object { $_.login -match '^\d+$' })
$exp = "$lab\MQL5\Experts\yeslab"
New-Item -ItemType Directory -Force -Path $exp, "$lab\MQL5\Profiles\Tester" | Out-Null
foreach ($ea in ($cuentas.ea | Select-Object -Unique)) {
    Copy-Item (Join-Path $dirInv "mq5\$ea.mq5") $exp -Force
    Start-Process "$lab\MetaEditor64.exe" -ArgumentList '/portable', "/compile:`"$exp\$ea.mq5`"", "/log:`"$exp\$ea.log`"" -Wait
    $r = (Get-Content "$exp\$ea.log" | Select-String '^Result').Line
    $L.Add("compilado $ea | $r")
    if ($r -notmatch '\b0 errors') { Fin "NO SE LANZA: $ea no compila en el laboratorio" }
}

# 3. Un test por EA, simbolo y .set (las cuentas con la misma combinacion comparten resultado)
$desde = (Get-Date).Date.AddDays(-$Dias); $hasta = (Get-Date).Date.AddDays(1)
$hechos = @{}
foreach ($c in $cuentas) {
    $clave = $c.ea + '|' + $c.simbolo + '|' + $c.set
    $salida = Join-Path $dst ("{0}_{1}_{2}.csv" -f $c.login, $c.ea, $c.simbolo)
    if ($hechos.ContainsKey($clave)) { if ($hechos[$clave]) { Copy-Item $hechos[$clave] $salida -Force }; continue }
    $hechos[$clave] = $null
    Copy-Item (Join-Path $dirInv "sets\$($c.set)") "$lab\MQL5\Profiles\Tester" -Force
    $csvTester = if ($c.ea -like 'ORB_US100_AGR*') { 'ORB_AGR_v018_backtest.csv' } else { "{0}_{1}_ops.csv" -f $c.ea, $c.simbolo }
    $f = Join-Path $common $csvTester
    if (Test-Path $f) { Move-Item $f (Join-Path $dst "viejos\$csvTester") -Force }
    $ini = "$lab\yeslab_replica.ini"
    @('[Tester]', "Expert=yeslab\$($c.ea).ex5", "ExpertParameters=$($c.set)", "Symbol=$($c.simbolo)", 'Period=M1', 'Model=4',
      'ExecutionMode=0', ('FromDate=' + $desde.ToString('yyyy.MM.dd')), ('ToDate=' + $hasta.ToString('yyyy.MM.dd')), 'ForwardMode=0',
      'Deposit=10000', 'Currency=USD', 'Leverage=100', 'Optimization=0', 'Visual=0', 'Report=yeslab_replica', 'ReplaceReport=1',
      'ShutdownTerminal=1') | Set-Content -Path $ini -Encoding ASCII
    $inicio = Get-Date
    $p = Start-Process "$lab\terminal64.exe" -ArgumentList '/portable', "/config:`"$ini`"" -PassThru
    if (-not $p.WaitForExit(1800 * 1000)) { $p.Kill(); $L.Add("$clave | FALLO: el tester tardo mas de 30 min"); continue }
    $rep = Get-ChildItem "$lab\yeslab_replica.*" -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -gt $inicio }
    if (-not $rep) { $L.Add("$clave | FALLO: el tester no escribio informe"); continue }
    if (Test-Path $f) { Move-Item $f $salida -Force } else { New-Item -ItemType File -Force -Path $salida | Out-Null }   # vacio = sin operaciones
    $n = [math]::Max(0, @(Get-Content $salida).Count - 1)
    $L.Add("$clave | $n operaciones | " + [int]((Get-Date) - $inicio).TotalSeconds + " s")
    $hechos[$clave] = $salida
}
($desde.ToString('yyyy-MM-dd') + ';' + (Get-Date).Date.ToString('yyyy-MM-dd')) | Set-Content -Path (Join-Path $dst 'periodo.txt') -Encoding ASCII
Fin "fin"
