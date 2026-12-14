$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Security.Cryptography.Pkcs
Add-Type -AssemblyName System.IO.Compression.FileSystem
$taskRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$file = Join-Path $taskRoot 'build-wp81\Undertale_WP81_ARM_experimental.appx'
$zip = [System.IO.Compression.ZipFile]::OpenRead($file)
try {
    $stream = $zip.GetEntry('AppxSignature.p7x').Open()
    $memory = [System.IO.MemoryStream]::new()
    try { $stream.CopyTo($memory) } finally { $stream.Dispose() }
    $data = $memory.ToArray()
    $memory.Dispose()
    $cms = [System.Security.Cryptography.Pkcs.SignedCms]::new()
    $cms.Decode([byte[]]$data[4..($data.Length - 1)])
    $cms.CheckSignature($true)
    'PASS: CMS signature is mathematically valid. The self-signed test certificate was not added to a system trust store.'
} finally { $zip.Dispose() }
