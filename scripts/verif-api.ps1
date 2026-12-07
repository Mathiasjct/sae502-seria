# Interroge la nouvelle API depuis l'hôte (HTTPS, redirection 9443) et enregistre les réponses.
$out = "$HOME\Documents\sae502-logs"
curl.exe -k -s https://127.0.0.1:9443/health -o "$out\api-health.json"
curl.exe -k -s https://127.0.0.1:9443/api/cables -o "$out\api-cables.json"
curl.exe -k -s https://127.0.0.1:9443/api/cables/CAB-03/chemin -o "$out\api-chemin-CAB-03.json"
curl.exe -k -s https://127.0.0.1:9443/api/dossiers -o "$out\api-dossiers.json"
curl.exe -k -s https://127.0.0.1:9443/ -o "$out\index.html"
