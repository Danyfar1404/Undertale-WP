$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$schemaRoot = Join-Path $taskRoot 'tools\toolchain\Windows Phone Kits\8.1\Include\WinRT'
$manifest = Join-Path $taskRoot 'build-wp81\package\AppxManifest.xml'
$schemas = [System.Xml.Schema.XmlSchemaSet]::new()
$schemas.XmlResolver = [System.Xml.XmlUrlResolver]::new()
foreach ($name in @('AppxManifestSchema2010_v3.xsd', 'AppxManifestSchema2013_v2.xsd', 'AppxManifestSchema2014.xsd', 'AppxPhoneManifestSchema2014.xsd')) {
    $schemaPath = Join-Path $schemaRoot $name
    $schemaDocument = [System.Xml.XmlDocument]::new()
    $schemaDocument.Load($schemaPath)
    $null = $schemas.Add($schemaDocument.DocumentElement.GetAttribute('targetNamespace'), $schemaPath)
}
$schemas.Compile()
$document = [System.Xml.XmlDocument]::new()
$document.Load($manifest)
$document.Schemas = $schemas
$script:validationErrors = [System.Collections.Generic.List[string]]::new()
$document.Validate([System.Xml.Schema.ValidationEventHandler]{ param($sender, $eventArgs) $script:validationErrors.Add($eventArgs.Message) })
if ($script:validationErrors.Count) { throw ($script:validationErrors -join "`n") }
'PASS: manifest validates against the Windows Phone 8.1 SDK schemas.'
