# Instala v023 y v005 (fuentes, compilacion y 15 .set) en MT5_FTMO_10K_A, B y C.
# No borra ni sobrescribe v022/v004, no abre terminales, no carga graficos y no usa el Strategy Tester.
$p = $PSScriptRoot
foreach ($x in 'A', 'B', 'C') {
    $d = "C:\Users\Jorge JB\MT5_FTMO_10K_$x"
    $e = "$d\MQL5\Experts\ORB"
    if (Get-Process terminal64 -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq "$d\terminal64.exe" }) { "$x ABIERTO: cierralo y repite"; continue }
    Copy-Item "$p\ORB_US100_AGR_v023.mq5", "$p\ORB_EnJuego_v005.mq5" $e
    Copy-Item "$p\*.set" "$d\MQL5\Presets"
    foreach ($n in 'ORB_US100_AGR_v023', 'ORB_EnJuego_v005') {
        Start-Process "$d\MetaEditor64.exe" -ArgumentList '/portable', "/compile:`"$e\$n.mq5`"", "/log:`"$e\$n.log`"" -Wait
        $r = (Get-Content "$e\$n.log" | Select-String '^Result').Line
        "$x $n | $r | ex5: $(Test-Path "$e\$n.ex5")"
    }
    "$x .set Standard: $(@(Get-ChildItem "$d\MQL5\Presets" -Filter '*Standard*.set').Count) de 15"
}
