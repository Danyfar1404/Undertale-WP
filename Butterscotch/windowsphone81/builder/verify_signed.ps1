param([Parameter(Mandatory=$true)][string]$Package,
      [Parameter(Mandatory=$true)][string]$Certificate)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Security
Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip=[System.IO.Compression.ZipFile]::OpenRead($Package)
try {
    $expected=[System.Security.Cryptography.X509Certificates.X509Certificate2]::new($Certificate)
    foreach($name in @('AppxSignature.p7x','AppxMetadata/CodeIntegrity.cat')) {
        $stream=$zip.GetEntry($name).Open()
        $memory=[IO.MemoryStream]::new()
        try {$stream.CopyTo($memory)} finally {$stream.Dispose()}
        $data=$memory.ToArray();$memory.Dispose()
        if($name.EndsWith('.p7x')) {$data=[byte[]]$data[4..($data.Length-1)]}
        $cms=[System.Security.Cryptography.Pkcs.SignedCms]::new()
        $cms.Decode($data)
        $cms.CheckSignature($true)
        if($cms.SignerInfos.Count -ne 1 -or $cms.SignerInfos[0].Certificate.Thumbprint -ne $expected.Thumbprint) {
            throw 'The signature does not match the exported CER.'
        }
        "PASS: $name signature matches the public certificate."
    }
} finally {$zip.Dispose()}
