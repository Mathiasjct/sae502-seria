# Télécharge le dossier de raccordement d'un parcours (HTTPS, via la redirection 9443)
$out = "$HOME\Documents\sae502-logs"
curl.exe -k -s https://127.0.0.1:9443/api/parcours/PAR-0001 -o "$out\parcours-PAR-0001.json"
curl.exe -k -s -D "$out\dossier-headers.txt" https://127.0.0.1:9443/api/parcours/PAR-0001/dossier -o "$out\dossier_PAR-0001.zip"
Get-Content "$out\dossier-headers.txt"
Get-Item "$out\dossier_PAR-0001.zip" | Select-Object Name, Length
