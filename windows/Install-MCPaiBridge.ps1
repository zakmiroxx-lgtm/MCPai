param(
    [string]$ExtensionId = "ebckpfkbimkdopkiiebiahdehbeaangb"
)

$ErrorActionPreference = 'Stop'

$manifestPath = Join-Path $PSScriptRoot "com.mcpai.bridge.json"
$hostPath = Join-Path $PSScriptRoot "mcpai_bridge.bat"
$manifest = @{
    name = "com.mcpai.bridge"
    description = "MCPai local Roblox Studio bridge"
    path = $hostPath
    type = "stdio"
    allowed_origins = @("chrome-extension://$ExtensionId/")
} | ConvertTo-Json -Depth 4

[System.IO.File]::WriteAllText($manifestPath, $manifest, [System.Text.UTF8Encoding]::new($false))

$registryPaths = @(
    "HKCU:\Software\Google\Chrome\NativeMessagingHosts\com.mcpai.bridge",
    "HKCU:\Software\Wow6432Node\Google\Chrome\NativeMessagingHosts\com.mcpai.bridge"
)

foreach ($registryPath in $registryPaths) {
    New-Item -Path $registryPath -Force | Out-Null
    New-ItemProperty -Path $registryPath -Name '(default)' -Value $manifestPath -PropertyType String -Force | Out-Null
}

Write-Host "Registered MCPai native messaging host for extension $ExtensionId"
Write-Host "Manifest: $manifestPath"
