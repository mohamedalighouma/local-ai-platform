$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
Write-Host "Connect your personal LinkedIn profile in Buffer. Create a key under Settings > API."
Write-Host "Required scopes: account:read, posts:read, posts:write, assets:write."
Start-Process "https://publish.buffer.com"
if ((Get-Content .env -Raw) -match "(?m)^BUFFER_API_KEY=[^\r\n\s]") { throw "A key may already be configured. Existing credentials preserved." }
$secure=Read-Host "Paste the Buffer key (hidden; remains on this PC)" -AsSecureString
$ptr=[Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
try {
 $key=[Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
 if ([string]::IsNullOrWhiteSpace($key) -or $key -match "[\s'\x00]") { throw "Invalid key" }
 $settings=@("MODE=preview","BUFFER_API_KEY='$key'","CONNECTED_ON="+(Get-Date -Format yyyy-MM-dd))
 [IO.File]::WriteAllLines((Join-Path $PWD '.env'),$settings,[Text.UTF8Encoding]::new($false))
} finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr); Remove-Variable key -ErrorAction SilentlyContinue }
$result=docker compose run --rm -T writer discover
if ($LASTEXITCODE -ne 0) {throw "Discovery failed; no posting attempted."}
$profiles=@(); $cur=$null
foreach ($line in $result) {
 if ($line -match "^BUFFER_ORG_ID=(.+)$") { if ($cur) {$profiles+=,$cur}; $cur=@{org=$Matches[1]} }
 elseif ($line -match "^BUFFER_CHANNEL_ID=(.+)$") {$cur.channel=$Matches[1]}
 elseif ($line -match "^BUFFER_PROFILE_NAME=(.+)$") {$cur.name=$Matches[1]}
}
if ($cur) {$profiles+=,$cur}
$matches=@($profiles | Where-Object { $_.name -match '(?i)^Mohamed\s+Ali\s+Gh?ouma$' })
if ($matches.Count -ne 1) {throw "Exactly one matching personal LinkedIn profile is required. No posts sent."}
$p=$matches[0]
if ($p.name -match "[\r\n']" -or $p.org -match "[\r\n']" -or $p.channel -match "[\r\n']") {throw "Unexpected profile data"}
Add-Content -Encoding utf8 .env @("BUFFER_ORG_ID='$($p.org)'","BUFFER_CHANNEL_ID='$($p.channel)'","BUFFER_PROFILE_NAME='$($p.name)'")
docker compose run --rm -T writer verify
if ($LASTEXITCODE -ne 0) {throw "Verification failed; no posts sent."}
Write-Host "Verified personal LinkedIn connection. Tell ChatGPT CONNECTED."
