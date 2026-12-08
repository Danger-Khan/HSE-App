# Author::ImaadUllahKhanYameen
# Builds the signed Play bundle: apk\HSE-Check-<version>.aab
# Needs key.properties (create it once with tools\scripts\make_upload_key.ps1, see docs\PUBLISHING.md).
Set-Location -LiteralPath (Split-Path $PSScriptRoot)
if (-not (Test-Path key.properties)) { throw 'No key.properties yet. Create the upload key first (docs\PUBLISHING.md).' }
$env:JAVA_HOME = "$env:USERPROFILE\.jdks\jbr-21.0.11"
$env:ANDROID_HOME = "$env:LOCALAPPDATA\Android\Sdk"
function Assert-Ok($what) { if ($LASTEXITCODE) { throw "$what failed" } }
npm.cmd run build; Assert-Ok 'web build'
npm.cmd run build:native; Assert-Ok 'native bridge build'
npx.cmd cap sync android; Assert-Ok 'sync'
node scripts/patch-native.mjs; Assert-Ok 'patch'
Push-Location android; .\gradlew.bat bundleRelease --no-daemon -q; $code = $LASTEXITCODE; Pop-Location
if ($code) { throw 'gradle failed' }
$version = (Get-Content package.json -Raw | ConvertFrom-Json).version
New-Item -ItemType Directory -Force apk | Out-Null
$out = "apk\HSE-Check-$version.aab"
Copy-Item android\app\build\outputs\bundle\release\app-release.aab $out -Force
$signer = & "$env:JAVA_HOME\bin\keytool.exe" -printcert -jarfile $out | Select-String 'Owner|SHA256'
if (-not $signer) { throw "$out is not signed" }
$signer
Write-Host "Upload this file: $((Resolve-Path $out).Path)"
