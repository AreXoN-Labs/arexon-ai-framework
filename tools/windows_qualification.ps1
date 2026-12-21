param(
    [Parameter(Mandatory=$true)][string] $Output,
    [ValidateSet('baseline','untrusted','trusted','disabled','removed')]
    [string] $Phase = 'baseline',
    [string] $Installer,
    [string] $ExpectedSha256,
    [string] $NativeCodex,
    [string] $Python,
    [string] $Delivery
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
if ([Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT) {
    throw 'Collect qualification evidence on native Windows.'
}
if ([bool]$Installer -ne [bool]$ExpectedSha256 -or
    ($ExpectedSha256 -and $ExpectedSha256 -notmatch '^[0-9a-fA-F]{64}$')) {
    throw 'Specify both the candidate and the independent SHA-256.'
}
if ([bool]$Delivery -and (!$NativeCodex -or !$Python)) {
    throw 'Application probes require the verified retained Delivery adapter, Codex and Python paths.'
}
$state = Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'AreXoN-Lite'
$drive = [IO.DriveInfo]::new([IO.Path]::GetPathRoot($state))
$proof = [ordered]@{
    schema = 'arexon-windows-qualification-v1'
    phase = $Phase
    utc = [DateTime]::UtcNow.ToString('o')
    nativeWindowsX64 = ([Environment]::Is64BitOperatingSystem -and
                         [System.Runtime.InteropServices.RuntimeInformation]::OSArchitecture.ToString() -eq 'X64')
    osVersion = [Environment]::OSVersion.Version.ToString()
    powershell = $PSVersionTable.PSVersion.ToString()
    fixedNtfs = ($drive.DriveType -eq [IO.DriveType]::Fixed -and $drive.DriveFormat -eq 'NTFS')
    reserve30GiB = ($drive.AvailableFreeSpace -ge 30GB)
    artifact = 'NOT_RUN'
    installedSelectorPresent = (Test-Path -LiteralPath (Join-Path $state 'active.json') -PathType Leaf)
    nativeCodexVersion = 'NOT_RUN'
    liveConfiguration = 'NOT_RUN'
}
if ($Installer) {
    $observed = (Get-FileHash -LiteralPath $Installer -Algorithm SHA256).Hash.ToLowerInvariant()
    $proof.artifact = [ordered]@{ sha256 = $observed; verified = ($observed -eq $ExpectedSha256.ToLowerInvariant()) }
}
if ($NativeCodex) {
    $item = Get-Item -LiteralPath $NativeCodex
    if ($item.Name -ine 'codex.exe' -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'Point to the authentic native Codex executable.'
    }
    $version = & $item.FullName --version 2>$null
    if ($LASTEXITCODE -eq 0 -and [string]$version -match '^codex-cli [0-9]+\.[0-9]+\.[0-9]+(?:[-+][A-Za-z0-9.-]+)?$') {
        $proof.nativeCodexVersion = [string]$version
    } else { $proof.nativeCodexVersion = 'UNAVAILABLE' }
}
if ($Delivery -and $proof.installedSelectorPresent) {
    $item = Get-Item -LiteralPath $Delivery
    $manifestPath = Join-Path $item.Directory.Parent.Parent.FullName 'bundle.json'
    if ($item.Name -ine 'windows_delivery.py' -or $item.FullName -notlike "$state\launchers\*\adapter\tools\windows_delivery.py" -or
        (Get-Item -LiteralPath $manifestPath).Length -gt 131072) {
        throw 'Choose the retained, verified installation adapter.'
    }
    $manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
    $expected = $manifest.adapter.'tools/windows_delivery.py'
    if ('sha256:' + (Get-FileHash -LiteralPath $item.FullName -Algorithm SHA256).Hash.ToLowerInvariant() -cne $expected) {
        throw 'The retained adapter does not match its manifest.'
    }
    $signer = Get-AuthenticodeSignature -LiteralPath $Python
    if ($signer.Status -ne 'Valid' -or
        $signer.SignerCertificate.Subject -notmatch '(^|,\s*)O=Python Software Foundation(,|$)') {
        throw 'Use the original Python interpreter verified at installation.'
    }
    $probe = & $Python -I -S -B $item.FullName --state-dir $state diagnose --native $NativeCodex 2>$null
    if ($LASTEXITCODE -eq 0) {
        $value = $probe | ConvertFrom-Json
        $proof.liveConfiguration = [ordered]@{
            nativeProjectTrust = [bool]$value.native_project_trust
            managedRequirements = [bool]$value.managed_requirements
            matchingRegistration = [bool]$value.matching_registration
            nativeMcpAdmitted = [bool]$value.native_mcp_admitted
            arexonSupportListed = [bool]$value.arexon_support
        }
        if ([string]$value.version -match '^[0-9][A-Za-z0-9.+-]{1,63}$') {
            $proof.liveConfiguration['applicationVersion'] = [string]$value.version
        }
    } else { $proof.liveConfiguration = 'UNAVAILABLE' }
}
# CreateNew prevents overwriting an observation. Never serialize the raw native reply.
$provider = $null
$driveInfo = $null
$resolvedOutput = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Output,[ref]$provider,[ref]$driveInfo)
if ($provider.Name -ne 'FileSystem') { throw 'Choose a local filesystem evidence file.' }
$stream = [IO.File]::Open($resolvedOutput,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
try {
    $bytes = [Text.UTF8Encoding]::new($false).GetBytes(($proof | ConvertTo-Json -Depth 5) + [Environment]::NewLine)
    $stream.Write($bytes,0,$bytes.Length)
} finally { $stream.Dispose() }
Write-Output 'Local qualification evidence written. No files were uploaded.'
