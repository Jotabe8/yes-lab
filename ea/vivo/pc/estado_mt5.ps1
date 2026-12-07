# Estado de los terminales MT5 y de los EAs ORB, para que Claude lo revise.
# Escribe estado_mt5.txt junto a este script. Lo lanza el Programador de tareas (ver INSTALAR.txt).
$ErrorActionPreference = 'SilentlyContinue'
$out = Join-Path $PSScriptRoot 'estado_mt5.txt'
$L = New-Object System.Collections.Generic.List[string]
$L.Add("generado: " + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + " (hora local)")
$L.Add("== procesos terminal64 ==")
$procs = Get-Process terminal64
if (-not $procs) { $L.Add("NINGUN MT5 ABIERTO") }
foreach ($p in $procs) { $L.Add(("pid {0} | inicio {1:yyyy-MM-dd HH:mm} | {2}" -f $p.Id, $p.StartTime, $p.Path)) }
# 03-12-2026: alerta de MT5 duplicado. Si la misma instalacion corre dos veces (una sin /portable), las dos
# operan la misma cuenta y duplican cada orden (UK100 del 03-12: 2 x -50,71).
$cim = Get-CimInstance Win32_Process -Filter "Name='terminal64.exe'"
foreach ($g in ($cim | Where-Object { $_.ExecutablePath } | Group-Object ExecutablePath | Where-Object { $_.Count -gt 1 })) {
    $det = ($g.Group | ForEach-Object { "pid {0} {1}" -f $_.ProcessId, $(if ($_.CommandLine -match '/portable') { '(portable, BUENO)' } else { '(SIN /portable, SOBRANTE)' }) }) -join ' ; '
    $L.Add("!!! ALERTA MT5 DUPLICADO: " + $g.Name + " abierto " + $g.Count + " veces -> " + $det + ". Cerrar el SOBRANTE ya: duplica todas las ordenes.")
}
$base = Join-Path $env:APPDATA 'MetaQuotes\Terminal'
$common = Join-Path $base 'Common\Files'
# Terminales: los de AppData (origin.txt) y los portables (15-11-2026: MT5_FTMO_10K_A/B; 17-11-2026: C. Guardan todo en su carpeta).
$terms = New-Object System.Collections.Generic.List[object]
$avisosFTMO = New-Object System.Collections.Generic.List[string]   # 29-11-2026: reglas de inactividad de FTMO
# 04-12-2026: inventario de yes-lab (ea/vivo): que EA, simbolo y fase lleva cada cuenta y la huella de cada .mq5
$avisosInv = New-Object System.Collections.Generic.List[string]
$dirInv = Join-Path $PSScriptRoot 'inventario'
$inv = $null; $huellas = @{}
if (Test-Path (Join-Path $dirInv 'cuentas.csv')) {
    $inv = @(Import-Csv (Join-Path $dirInv 'cuentas.csv') -Delimiter ';')
    Import-Csv (Join-Path $dirInv 'huellas.csv') -Delimiter ';' | ForEach-Object { $huellas[$_.archivo] = $_.sha256 }
} else { $avisosInv.Add("falta inventario\cuentas.csv junto al script") }
foreach ($d in Get-ChildItem $base -Directory) {
    $orig = Join-Path $d.FullName 'origin.txt'
    if (-not (Test-Path $orig)) { continue }
    $inst = (Get-Content $orig -Encoding Unicode | Select-Object -First 1)
    $terms.Add([pscustomobject]@{ Inst = $inst; Data = $d.FullName; Tag = $d.Name.Substring(0,8) })
}
$portables = @('C:\Users\Jorge JB\MT5_FTMO_10K_A', 'C:\Users\Jorge JB\MT5_FTMO_10K_B', 'C:\Users\Jorge JB\MT5_FTMO_10K_C')
foreach ($p in $procs) { if ($p.Path) { $portables += (Split-Path $p.Path -Parent) } }
foreach ($dir in ($portables | Select-Object -Unique)) {
    if (-not (Test-Path (Join-Path $dir 'MQL5'))) { continue }
    # 02-12-2026: si la misma instalacion tiene ademas carpeta de datos en AppData (se abrio una vez sin /portable),
    # se lee la carpeta cuyo log de EAs sea mas reciente. Antes se leia siempre la de AppData y la cuenta A salia
    # "sin EAs desde el 30/11 14:28" aunque el MT5 portable seguia operando.
    $prev = $terms | Where-Object { $_.Inst -eq $dir } | Select-Object -First 1
    if ($prev) {
        $lp = Get-ChildItem (Join-Path $dir 'MQL5\Logs') -Filter *.log | Sort-Object LastWriteTime -Descending | Select-Object -First 1
        $la = Get-ChildItem (Join-Path $prev.Data 'MQL5\Logs') -Filter *.log | Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if ($lp -and (-not $la -or $lp.LastWriteTime -gt $la.LastWriteTime)) { $prev.Data = $dir; $prev.Tag = (Split-Path $dir -Leaf) }
        continue
    }
    # un portable sin cuenta conectada todavia (sin config\accounts.dat) y cerrado no se vigila
    $abiertoP = [bool]($procs | Where-Object { $_.Path -and ((Split-Path $_.Path -Parent) -eq $dir) })
    if (-not $abiertoP -and -not (Test-Path (Join-Path $dir 'config\accounts.dat'))) { continue }
    $terms.Add([pscustomobject]@{ Inst = $dir; Data = $dir; Tag = (Split-Path $dir -Leaf) })
}
foreach ($t in $terms) {
    $abierto = [bool]($procs | Where-Object { $_.Path -and ((Split-Path $_.Path -Parent) -eq $t.Inst) })
    $L.Add("")
    $L.Add("== terminal: " + $t.Inst + $(if ($abierto) { ' (abierto)' } else { ' (CERRADO)' }) + " ==")
    $tl = Get-ChildItem (Join-Path $t.Data 'Logs') -Filter *.log | Where-Object { $_.Name -match '^\d{8}\.log$' } | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($tl) {
        $L.Add("log terminal: " + $tl.Name + " (modificado " + $tl.LastWriteTime.ToString('yyyy-MM-dd HH:mm') + ")")
        Get-Content $tl.FullName -Encoding Unicode | Select-String -Pattern 'authorized on|automated trading is|expert .* (loaded|removed)|connection to .* lost|disconnect|error|failed' | Select-Object -Last 15 | ForEach-Object { $L.Add("  " + $_.Line) }
    }
    # El MT5 de laboratorio (C:\MT5_Lab) no es una cuenta: no se resumen sus EAs (15-11-2026; ahi estaban las pruebas del GER40, descartado)
    if ($t.Inst -like 'C:\MT5_Lab*') { $L.Add("  (laboratorio: no es una cuenta, no se evalua)"); continue }
    $el = Get-ChildItem (Join-Path $t.Data 'MQL5\Logs') -Filter *.log | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($el) {
        $L.Add("log EAs: " + $el.Name + " (modificado " + $el.LastWriteTime.ToString('yyyy-MM-dd HH:mm') + ")")
        Get-Content $el.FullName -Encoding Unicode | Select-Object -Last 12 | ForEach-Object { $L.Add("  " + $_) }
    }
    # --- Resumen de la cuenta de este terminal (15-11-2026): cuenta, fase, balance y operacion del dia ---
    $login = $null; $server = $null
    $logsT = Get-ChildItem (Join-Path $t.Data 'Logs') -Filter *.log | Where-Object { $_.Name -match '^\d{8}\.log$' } | Sort-Object LastWriteTime -Descending | Select-Object -First 5
    foreach ($lf in $logsT) {
        $au = Get-Content $lf.FullName -Encoding Unicode | Select-String "'(\d+)': authorized on (\S+)" | Select-Object -Last 1
        if ($au) { $login = $au.Matches[0].Groups[1].Value; $server = $au.Matches[0].Groups[2].Value; break }
    }
    if (-not $login) { $L.Add("CUENTA: sin cuenta conectada todavia"); continue }
    $eaLogs = Get-ChildItem (Join-Path $t.Data 'MQL5\Logs') -Filter *.log | Sort-Object LastWriteTime -Descending | Select-Object -First 10
    $fase = '?'; $bal = '?'; $suelo = '?'
    foreach ($lf in $eaLogs) {
        $c = Get-Content $lf.FullName -Encoding Unicode
        if ($fase -eq '?') { $m = $c | Select-String 'modelo FTMO (\S+) \| ([^|]+?) \|' | Select-Object -Last 1; if ($m) { $fase = $m.Matches[0].Groups[1].Value + ' ' + $m.Matches[0].Groups[2].Value.Trim() } }
        if ($bal -eq '?') { $m = $c | Select-String 'balance ([\d.]+) \| suelo[^\d]*([\d.]+)' | Select-Object -Last 1; if ($m) { $bal = $m.Matches[0].Groups[1].Value; $suelo = $m.Matches[0].Groups[2].Value } }
        if ($fase -ne '?' -and $bal -ne '?') { break }
    }
    # CSV de esta cuenta: v020 escribe ORB_AGR_v018_live_<cuenta>.csv; la cuenta real (v019) usa ORB_AGR_v018_live.csv (+ ORB_AGR_live.csv del v017)
    $csvC = Join-Path $common ("ORB_AGR_v018_live_" + $login + ".csv")
    if (-not (Test-Path $csvC)) {
        $csvC = $null
        if ($login -eq '531498006') { foreach ($f in 'ORB_AGR_v018_live.csv', 'ORB_AGR_live.csv') { $p = Join-Path $common $f; if (Test-Path $p) { $csvC = $p; break } } }
    }
    $hoySrv = (Get-Date).AddHours(1).ToString('yyyy.MM.dd')   # hora del servidor FTMO = Madrid + 1 h
    $opHoy = $null
    if ($csvC -and (Test-Path $csvC)) {
        $rows = @(Import-Csv $csvC -Delimiter ';')
        $h = $rows | Where-Object { $_.Fecha -eq $hoySrv } | Select-Object -Last 1
        if ($h) { $opHoy = "{0} {1} lotes, salida {2} a las {3}, R {4}, PnL {5}" -f $h.Lado, $h.Lotes, $h.Salida, $h.Hora, $h.R, $h.PnL_neto }
        if ($rows.Count -gt 0 -and $bal -eq '?') { $bal = $rows[-1].Balance }
    }
    if (-not $opHoy) {
        $hl = Join-Path $t.Data ("MQL5\Logs\" + (Get-Date -Format 'yyyyMMdd') + ".log")
        if (Test-Path $hl) {
            $u = Get-Content $hl -Encoding Unicode | Select-String 'ORB: |FASE SUPERADA|CUENTA AGOTADA|ORB_L|ORB_S' | Select-Object -Last 1
            if ($u) { $opHoy = ($u.Line -replace '^.*?\)\s+', '') }
        }
    }
    if (-not $opHoy) { $opHoy = 'sin decision todavia (se decide a las 16:40 servidor, 15:40 Madrid)' }
    $L.Add(("CUENTA {0} ({1}) | fase: {2} | balance {3} | suelo {4} | CSV {5}" -f $login, $server, $fase, $bal, $suelo, $(if ($csvC) { Split-Path $csvC -Leaf } else { 'ninguno todavia' })))
    $L.Add("  operacion del dia: " + $opHoy)
    # --- 04-12-2026: inventario. Huella del .mq5 del terminal y fase del log del EA frente a inventario\cuentas.csv.
    # (05-12: quitada la comprobacion de EAs cargados por los logs del terminal: daba falsos avisos. Que cada EA
    # escriba su linea diaria lo revisa yes-lab metodo/revisar_reglas.py con las copias de logs\) ---
    if ($inv -and $abierto) {
        $esp = @($inv | Where-Object { $_.login -eq $login })
        if ($esp.Count -eq 0) { $avisosInv.Add("$login no esta en cuentas.csv"); $L.Add("  INVENTARIO: la cuenta no esta en cuentas.csv") }
        else {
            $mal = New-Object System.Collections.Generic.List[string]
            foreach ($ea in ($esp.ea | Select-Object -Unique)) {
                $fu = Get-ChildItem (Join-Path $t.Data 'MQL5\Experts') -Recurse -Filter ($ea + '.mq5') | Select-Object -First 1
                if (-not $fu) { $L.Add("  inventario: $ea.mq5 no esta en MQL5\Experts (no se puede comprobar su huella)") }
                elseif ((Get-FileHash $fu.FullName -Algorithm SHA256).Hash -ne $huellas["mq5/$ea.mq5"]) { $mal.Add("$ea.mq5 distinto del de yes-lab ($($fu.FullName))") }
            }
            foreach ($fl in ($esp | Where-Object { $_.fase_log } | Select-Object -First 1)) { if ($fase -ne '?' -and $fase -ne $fl.fase_log) { $mal.Add("fase del log '$fase', se esperaba '$($fl.fase_log)' (.set equivocado?)") } }
            if ($mal.Count -eq 0) { $L.Add("  inventario: OK (fuentes iguales a yes-lab y fase correcta)") }
            foreach ($m in $mal) { $L.Add("  INVENTARIO: " + $m); $avisosInv.Add("$login " + $m) }
        }
    }
    # --- 29-11-2026: Terminos FTMO 13.2.3 (cuentas 10K) ---
    # (a) 30 dias naturales sin abrir ninguna operacion -> pueden cerrar la cuenta. Aviso desde 25 dias.
    # (b) perdida entre el 8 % y el 10 % del capital inicial durante mas de 30 dias -> pueden cerrarla. Aviso en cuanto entra.
    $invF = [Globalization.CultureInfo]::InvariantCulture
    $ult = $null
    $csvsC = @(); if ($csvC) { $csvsC += $csvC }
    $csvsC += @(Get-ChildItem $common -Filter ("ORB_EnJuego_v00*_" + $login + "_ops.csv") | ForEach-Object { $_.FullName })
    foreach ($cf in $csvsC) {
        foreach ($rw in @(Import-Csv $cf -Delimiter ';')) {
            $fs = if ($rw.Fecha) { $rw.Fecha } elseif ($rw.apertura) { $rw.apertura.Substring(0, 10) } else { $null }
            if ($fs) { $dt = [datetime]::ParseExact($fs, 'yyyy.MM.dd', $invF); if (-not $ult -or $dt -gt $ult) { $ult = $dt } }
        }
    }
    if ($ult) {
        $sin = [int]((Get-Date).Date - $ult.Date).TotalDays
        if ($sin -ge 25) { $L.Add("  AVISO FTMO 13.2.3(a): $sin dias sin operar (a los 30 FTMO puede cerrar la cuenta)"); $avisosFTMO.Add("$login $sin dias sin operar") }
    }
    $bn = 0.0
    if ([double]::TryParse([string]$bal, [Globalization.NumberStyles]::Float, $invF, [ref]$bn) -and $bn -gt 0 -and $bn -le 9200) {
        $L.Add("  AVISO FTMO 13.2.3(b): balance $bal, entre -8 % y -10 % de 10.000. Si sigue asi mas de 30 dias, FTMO puede cerrar la cuenta")
        $avisosFTMO.Add("$login entre -8 y -10 %")
    }
}
$common = Join-Path $base 'Common\Files'
$L.Add("")
$L.Add("== CSV de operaciones (Common\Files) ==")
# el ORB GER40 v100 esta descartado (15-11-2026): sus CSV (ORB_GER40_*) no se listan ni se copian. Los de la V2 en GER40 si (16-11-2026)
Get-ChildItem $common -Filter *.csv | Where-Object { $_.Name -notmatch '^ORB_GER40' } | Sort-Object LastWriteTime -Descending | Select-Object -First 10 | ForEach-Object { $L.Add(("{0} | {1:yyyy-MM-dd HH:mm} | {2} bytes" -f $_.Name, $_.LastWriteTime, $_.Length)) }

# --- Vigilancia SPRT del ORB US100 (14-11-2026, sustituye "parar si R media < 0 tras 100 ops") ---
# SPRT de Wald H1 +0,12 R / H0 0, sigma 1,80 R, alfa 5 %, beta 20 % (yes-lab metodo/vigilancia.py):
#   parar si suma R <= -42,1 + 0,06*n ; confirmar si suma R >= +74,9 + 0,06*n. El primer limite cruzado manda.
# Cuenta las ops reales del v017 (ORB_AGR_live.csv, hasta el 06/11), de la cuenta real 531498006 con v018 y desde el
# 15-11-2026 v019 (ORB_AGR_v018_live.csv) y de las cuentas nuevas con v020 a v023 (ORB_AGR_v018_live_<cuenta>.csv, el nombre no cambia en la v023). Todas las cuentas operan la misma senal: el SPRT cuenta UNA operacion
# por dia (la del primer CSV que la tenga) y debajo se resume cada cuenta por separado.
$L.Add("")
$L.Add("== SPRT ORB US100 (FTMO 10K) ==")
$inv = [Globalization.CultureInfo]::InvariantCulture
$liveFiles = @()
foreach ($f in 'ORB_AGR_live.csv', 'ORB_AGR_v018_live.csv') { $p = Join-Path $common $f; if (Test-Path $p) { $liveFiles += Get-Item $p } }
$liveFiles += Get-ChildItem $common -Filter 'ORB_AGR_v018_live_*.csv' | Sort-Object Name
$todas = @(); $porCuenta = @()
foreach ($fi in $liveFiles) {
    $rows = @(Import-Csv $fi.FullName -Delimiter ';' | ForEach-Object { [pscustomobject]@{ dia = $_.Fecha; k = $_.Fecha + ' ' + $_.Hora; R = [double]::Parse($_.R, $inv) } })
    $todas += $rows
    if ($rows.Count -gt 0) {
        $sr = ($rows | Measure-Object R -Sum).Sum
        $porCuenta += ("  {0}: {1} ops | suma R {2} | R media {3}" -f $fi.Name, $rows.Count, $sr.ToString('+0.00;-0.00', $inv), ($sr / $rows.Count).ToString('+0.000;-0.000', $inv))
    }
}
$vistos = @{}; $ops = @()
foreach ($o in $todas) { if (-not $vistos.ContainsKey($o.dia)) { $vistos[$o.dia] = $true; $ops += $o } }
$ops = $ops | Sort-Object k
$cLo = [math]::Log(0.20 / 0.95) * 1.80 * 1.80 / 0.12; $cHi = [math]::Log(0.80 / 0.05) * 1.80 * 1.80 / 0.12; $pend = 0.06
$suma = 0.0; $n = 0; $estado = 'SEGUIR'; $en = $null
foreach ($o in $ops) {
    $n++; $suma += $o.R
    if (-not $en) {
        if ($suma -le $cLo + $pend * $n) { $estado = 'PARAR'; $en = $n }
        elseif ($suma -ge $cHi + $pend * $n) { $estado = 'CONFIRMADO'; $en = $n }
    }
}
$lin = "SPRT (una op por dia): {0} ops | suma R {1} | parar si <= {2} (-42,1 + 0,06 x {0}) | confirmar si >= {3} -> {4}" -f $n, $suma.ToString('+0.00;-0.00', $inv), ($cLo + $pend * $n).ToString('0.0', $inv), ($cHi + $pend * $n).ToString('+0.0', $inv), $estado
if ($en) { $lin += " (en la operacion $en)" }
$L.Add($lin)
$L.Add(("margen hasta parar: {0} R" -f ($suma - ($cLo + $pend * $n)).ToString('0.0', $inv)))
$L.Add("Por cuenta (CSV live):")
foreach ($c in $porCuenta) { $L.Add($c) }

# --- ORB "en juego" V2 v003/v004/v005 (16, 19 y 25-11-2026): CSV ORB_EnJuego_v00[345]_<simbolo>_<cuenta>_ops.csv, columna r_bruto ---
# Regla de parada vigente (ruta/REGLA_PARADA_V2.md, 29-11-2026): pausar V2 en una cuenta cuando su suma de R llega a -10 R;
# a las 232 ops reales (contando una vez la misma operacion repetida en A/B/C) retirar V2 si la R media es < 0.
# Cada posicion cuenta una vez: con dos MT5 abiertos el EA escribe dos veces el mismo cierre (03-12-2026).
$L.Add("")
$L.Add("== ORB en juego V2 (por cuenta y simbolo) ==")
$v2Files = @(Get-ChildItem $common -Filter 'ORB_EnJuego_v00*_ops.csv' | Where-Object { $_.Name -match '^ORB_EnJuego_v00[345]_.*_\d+_ops\.csv$' } | Sort-Object Name)
if ($v2Files.Count -eq 0) { $L.Add("  sin operaciones todavia") }
$v2PorCuenta = @{}; $v2Sistema = @{}; $avisosV2 = @()
foreach ($fi in $v2Files) {
    $m = [regex]::Match($fi.Name, '^ORB_EnJuego_v00[345]_(.+)_(\d+)_ops\.csv$'); $sim = $m.Groups[1].Value.Split('.')[0]; $cta = $m.Groups[2].Value
    $filas = @(Import-Csv $fi.FullName -Delimiter ';' | Where-Object { $_.r_bruto -ne $null -and $_.r_bruto -ne '' } | Group-Object posicion | ForEach-Object { $_.Group[0] })
    $rows = @($filas | ForEach-Object { [double]::Parse($_.r_bruto, $inv) })
    if ($rows.Count -gt 0) {
        $sr = ($rows | Measure-Object -Sum).Sum
        $L.Add(("  {0}: {1} ops | suma R {2} | R media {3}" -f $fi.Name, $rows.Count, $sr.ToString('+0.00;-0.00', $inv), ($sr / $rows.Count).ToString('+0.000;-0.000', $inv)))
        $v2PorCuenta[$cta] = $v2PorCuenta[$cta] + $sr
    }
    # la misma operacion en A/B/C: mismo simbolo y mismo dia de entrada; vale la primera que se lee
    foreach ($f in $filas) { $k = $sim + ' ' + $f.apertura.Substring(0, 10); if (-not $v2Sistema.ContainsKey($k)) { $v2Sistema[$k] = [double]::Parse($f.r_bruto, $inv) } }
}
foreach ($cta in ($v2PorCuenta.Keys | Sort-Object)) {
    $sc = $v2PorCuenta[$cta]; $txt = 'seguir'
    if ($sc -le -10) { $txt = 'PAUSAR V2 en esta cuenta'; $avisosV2 += ("V2 cuenta {0}: suma {1} R, pausar" -f $cta, $sc.ToString('0.0', $inv)) }
    $L.Add(("  cuenta {0}: suma R {1} (pausa a -10) -> {2}" -f $cta, $sc.ToString('+0.00;-0.00', $inv), $txt))
}
$estadoV2 = 'SEGUIR'
if ($v2Sistema.Count -gt 0) {
    $nv = $v2Sistema.Count
    $sv = ($v2Sistema.Values | Measure-Object -Sum).Sum
    $mv = $sv / $nv
    if ($nv -ge 232 -and $mv -lt 0) { $estadoV2 = 'RETIRAR V2' }
    $L.Add(("  SISTEMA V2 (cada operacion una vez aunque se repita en A/B/C): {0} de 232 ops | suma R {1} | R media {2} (bruta, sin costes) -> {3}" -f $nv, $sv.ToString('+0.00;-0.00', $inv), $mv.ToString('+0.000;-0.000', $inv), $estadoV2))
}
if ($avisosInv.Count -gt 0) { $L.Add(""); $L.Add("== AVISOS INVENTARIO (cuentas.csv de yes-lab) =="); foreach ($a in $avisosInv) { $L.Add("  " + $a) } }
if ($avisosFTMO.Count -gt 0) { $L.Add(""); $L.Add("== AVISOS REGLAS FTMO (inactividad) =="); foreach ($a in $avisosFTMO) { $L.Add("  " + $a) } }
$L | Set-Content -Path $out -Encoding UTF8
# copia de los CSV del EA para que Claude pueda comparar con lo esperado
$dst = Join-Path $PSScriptRoot 'csv'
New-Item -ItemType Directory -Force -Path $dst | Out-Null
Get-ChildItem $common -Filter 'ORB_*.csv' | Where-Object { $_.Name -notmatch '^ORB_GER40' } | Copy-Item -Destination $dst -Force
# copia del log de EAs de hoy de cada terminal (detalle completo de la operacion del dia)
$dlog = Join-Path $PSScriptRoot 'logs'
New-Item -ItemType Directory -Force -Path $dlog | Out-Null
$hoy = Get-Date -Format 'yyyyMMdd'
foreach ($t in $terms) {
    $f = Join-Path $t.Data ("MQL5\Logs\" + $hoy + ".log")
    if (Test-Path $f) {
        $dest = Join-Path $dlog ($hoy + "_" + $t.Tag + ".txt")
        Get-Content $f -Encoding Unicode | Set-Content -Path $dest -Encoding UTF8
    }
}
# --- 04-12-2026 (pedido por Jorge): lineas del filtro de volatilidad del ORB US100 de hoy, por cuenta ---
# Se guardan en filtro_vol\<yyyyMMdd>.txt para que Claude lea el dato del propio EA sin abrir MQL5\Logs.
# El ORB decide a las 16:40 servidor (15:40 Madrid): antes de esa hora solo hay lineas de inicio/diagnostico.
$dfv = Join-Path $PSScriptRoot 'filtro_vol'
New-Item -ItemType Directory -Force -Path $dfv | Out-Null
$patFV = 'volatilidad|percentil|ATR|hoy no opera|sin abrir operacion|DIAGNOSTICO|tope|filtro|bloquead'
$fvL = New-Object System.Collections.Generic.List[string]
$fvL.Add('generado: ' + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + ' (hora local)')
foreach ($t in $terms) {
    if ($t.Inst -match 'MT5_Lab') { continue }
    $fvL.Add('== ' + $t.Tag + ' (' + $t.Inst + ') ==')
    $f = Join-Path $t.Data ("MQL5\Logs\" + $hoy + ".log")
    if (Test-Path $f) {
        $m = @(Get-Content $f -Encoding Unicode | Where-Object { $_ -match 'ORB_US100' -and $_ -match $patFV })
        if ($m.Count -gt 0) { foreach ($x in $m) { $fvL.Add('  ' + $x) } }
        else { $fvL.Add('  (sin lineas del filtro todavia: el ORB decide a las 15:40 Madrid)') }
    } else { $fvL.Add('  (sin log de EAs hoy)') }
}
$fvL | Set-Content -Path (Join-Path $dfv ($hoy + '.txt')) -Encoding UTF8

# --- Aviso al movil con ntfy (app ntfy, suscribirse al canal de $topic) ---
# Avisa siempre que algo falle; si todo va bien, solo los lunes. Con -Prueba avisa siempre.
$topic = 'orb-jorge-ba8cc99d48'
$usarNtfy = $false   # Jorge lo deja para mas adelante (2026-10-26); poner $true para activarlo
$prueba = $args -contains '-Prueba'
$fallos = New-Object System.Collections.Generic.List[string]
if (-not $procs) { $fallos.Add('MT5 cerrado') }
if ($estado -eq 'PARAR') { $fallos.Add('SPRT ORB US100: PARAR') }
if ($estadoV2 -eq 'RETIRAR V2') { $fallos.Add('V2: R media < 0 tras 232 ops') }
foreach ($a in $avisosV2) { $fallos.Add($a) }
foreach ($a in $avisosFTMO) { $fallos.Add('FTMO: ' + $a) }
foreach ($a in $avisosInv) { $fallos.Add('Inventario: ' + $a) }
foreach ($t in $terms) {
    $tl = Get-ChildItem (Join-Path $t.Data 'Logs') -Filter *.log | Where-Object { $_.Name -match '^\d{8}\.log$' } | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($tl) {
        $at = Get-Content $tl.FullName -Encoding Unicode | Select-String 'automated trading is (enabled|disabled)' | Select-Object -Last 1
        if ($at -and $at.Line -match 'disabled') { $fallos.Add('Algo Trading desactivado') }
        $ex = Get-Content $tl.FullName -Encoding Unicode | Select-String 'expert .* (loaded|removed)' | Select-Object -Last 1
        if ($ex -and $ex.Line -match 'removed') { $fallos.Add('EA quitado del grafico') }
    }
}
# 06-12-2026: alarma de silencio (mas fallos + ping a Healthchecks). En archivo aparte y con try/catch:
# si alarma.ps1 falla, el resto del estado sigue igual.
try { . (Join-Path $PSScriptRoot 'alarma.ps1') @args } catch { Add-Content -Path $out -Value ('alarma.ps1 fallo: ' + $_) }
if ($fallos.Count -gt 0) {
    $titulo = 'Revisa MT5: ' + ($fallos -join ', '); $tags = 'warning'; $prio = 'high'
} else {
    $titulo = 'EAs funcionando'; $tags = 'white_check_mark'; $prio = 'default'
}
if ($prueba) { $titulo = '[Prueba] ' + $titulo }
$cuerpo = ("{0} MT5 abierto(s) | {1}" -f @($procs).Count, (Get-Date -Format 'dd/MM HH:mm'))
if ($usarNtfy -and ($fallos.Count -gt 0 -or (Get-Date).DayOfWeek -eq 'Monday' -or $prueba)) {
    $h = @{ 'Title' = $titulo; 'Tags' = $tags; 'Priority' = $prio }
    Invoke-RestMethod -Method Post -Uri "https://ntfy.sh/$topic" -Headers $h -Body ([Text.Encoding]::UTF8.GetBytes($cuerpo)) -ContentType 'text/plain; charset=utf-8' | Out-Null
}
