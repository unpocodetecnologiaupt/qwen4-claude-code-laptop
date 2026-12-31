while ($true) {
  Clear-Host
  "REGISTRO DE LAS PRUEBAS  $(Get-Date -Format HH:mm:ss)"; ""
  "--- Avisos"; Get-Content C:\AI\pruebas-qwen4\progreso.txt -Encoding utf8 -Tail 15
  ""; "--- Velocidad de la repetición (cada minuto)"; Get-Content C:\AI\pruebas-qwen4\velocidad-repeticion.log -Encoding utf8 -Tail 15
  Start-Sleep 10
}
