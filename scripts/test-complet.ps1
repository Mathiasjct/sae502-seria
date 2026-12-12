# Test fonctionnel complet de l'application deployee (via HTTPS, redirection 9443).
# Sorties dans Documents\sae502-logs\test-complet (analysees ensuite).
$base = "https://127.0.0.1:9443"
$out = "$HOME\Documents\sae502-logs\test-complet"
New-Item -ItemType Directory -Force $out | Out-Null
Remove-Item "$out\*" -Force -ErrorAction SilentlyContinue
function Appel($nom, $methode, $chemin, $corps) {
    $a = @("-k", "-s", "-m", "30", "-o", "$out\$nom", "-w", "%{http_code}", "-X", $methode, "$base$chemin")
    if ($corps) {
        Set-Content -Path "$out\_corps.tmp" -Value $corps -Encoding ascii
        $a += @("-H", "Content-Type: application/json", "-d", "@$out\_corps.tmp")
    }
    $code = & curl.exe @a
    "$nom`t$methode $chemin`t$code" | Add-Content "$out\_resume.tsv"
    return $code
}
Appel "health.json" GET "/health" $null | Out-Null
Appel "index.html" GET "/" $null | Out-Null
Appel "cables.json" GET "/api/cables" $null | Out-Null
$cables = Get-Content "$out\cables.json" -Raw | ConvertFrom-Json
foreach ($c in $cables) {
    $code = $c.code
    Appel "chemin-$code.json" GET "/api/cables/$code/chemin" $null | Out-Null
    $corps = @{ cable = $code; client = "TEST A-Z" } | ConvertTo-Json -Compress
    Appel "demande-$code.json" POST "/api/demandes" $corps | Out-Null
    $d = Get-Content "$out\demande-$code.json" -Raw | ConvertFrom-Json
    if ($d.ref) {
        $r = $d.ref
        Appel "dossier-$r.json" GET "/api/dossiers/$r" $null | Out-Null
        Appel "dossier-$r.html" GET "/dossiers/$r" $null | Out-Null
        Appel "dossier-$r.xlsx" GET "/api/dossiers/$r/xlsx" $null | Out-Null
    }
}
Appel "neg-cable-inconnu.json" POST "/api/demandes" '{"cable":"CAB-99","client":"x"}' | Out-Null
Appel "neg-sans-client.json" POST "/api/demandes" '{"cable":"CAB-01"}' | Out-Null
Appel "neg-dossier-inconnu.json" GET "/api/dossiers/DOS-9999" $null | Out-Null
Appel "neg-xlsx-inconnu.json" GET "/api/dossiers/DOS-9999/xlsx" $null | Out-Null
Appel "dossiers-final.json" GET "/api/dossiers" $null | Out-Null
Remove-Item "$out\_corps.tmp" -Force -ErrorAction SilentlyContinue
"FIN" | Add-Content "$out\_resume.tsv"
Write-Host "Test termine."
