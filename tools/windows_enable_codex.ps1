param([string] $NativeCodex, [string] $Python)
# Explicit opt-in for this PowerShell session. Nothing is written to profiles or PATH.
if (!(Get-Variable -Name 'PSVersionTable' -ErrorAction SilentlyContinue) -or
    [Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT) {
    throw 'Windows PowerShell or PowerShell on native Windows is required.'
}
$resolved = Get-Command codex -ErrorAction SilentlyContinue
if ($resolved -and $resolved.CommandType -in @('Alias','Function','Filter')) {
    throw 'This PowerShell session already defines codex. Use a fresh session to opt in.'
}
if (!$NativeCodex) {
    $cmd = Get-Command codex.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1
    $NativeCodex = $cmd.Source
}
if (!$Python) {
    $cmd = Get-Command python.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1
    $Python = $cmd.Source
}
$NativeCodex = [IO.Path]::GetFullPath($NativeCodex)
$Python = [IO.Path]::GetFullPath($Python)
if ([IO.Path]::GetFileName($NativeCodex) -ine 'codex.exe' -or
    !(Test-Path -LiteralPath $NativeCodex -PathType Leaf)) {
    throw 'An existing native codex.exe is required.'
}
$signature = Get-AuthenticodeSignature -LiteralPath $Python
if ($signature.Status -ne 'Valid' -or
    $signature.SignerCertificate.Subject -notmatch '(^|,\s*)O=Python Software Foundation(,|$)') {
    throw 'Select the original Python Software Foundation interpreter used by setup.'
}
$state = Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'AreXoN-Lite'
$probe = Join-Path $PSScriptRoot 'windows_delivery.py'
$manifestPath = Join-Path (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent) 'bundle.json'
if (!$probe.StartsWith((Join-Path $state 'launchers') + '\',[StringComparison]::OrdinalIgnoreCase)) {
    throw 'Load the verified retained helper from the private installation.'
}
$stateAcl = Get-Acl -LiteralPath $state
$user = [Security.Principal.WindowsIdentity]::GetCurrent().User
$access = @($stateAcl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier]))
if ($stateAcl.GetOwner([Security.Principal.SecurityIdentifier]) -ne $user -or
    !$stateAcl.AreAccessRulesProtected -or $access.Count -ne 1 -or
    $access[0].IdentityReference -ne $user -or
    $access[0].AccessControlType -ne [Security.AccessControl.AccessControlType]::Allow) {
    throw 'The state directory differs from the private installation.'
}
$part = Get-Item -LiteralPath $PSScriptRoot
while ($part) {
    if ($part.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw 'A retained launcher ancestor is redirected.'
    }
    $part = $part.Parent
}
$manifestItem = Get-Item -LiteralPath $manifestPath
if ($manifestItem.Length -gt 131072 -or ($manifestItem.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
    throw 'The retained manifest is redirected or oversized.'
}
$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
$adapterRoot = Split-Path $PSScriptRoot -Parent
$probePin = $manifest.adapter.'tools/windows_delivery.py'
$needed = @('src/arexon_bootstrap.py','tools/lifecycle.py','tools/update_candidate.py',
            'tools/windows_candidate.py','tools/windows_delivery.py','tools/windows_onboarding.py',
            'tools/automatic_codex.py','tools/codex_project.py','tools/daily.py',
            'tools/project_registry.py','tools/task_support.py','src/arexon/__init__.py',
            'src/arexon/state/__init__.py','src/arexon/contracts/__init__.py',
            'src/arexon/contracts/validation.py')
foreach ($rel in $needed) {
    $file = Get-Item -LiteralPath (Join-Path $adapterRoot $rel)
    $prefix = $file.Directory
    while ($prefix -and $prefix.FullName.StartsWith($adapterRoot,[StringComparison]::OrdinalIgnoreCase)) {
        if ($prefix.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'A retained component is redirected.' }
        $prefix = $prefix.Parent
    }
    $entry = $manifest.adapter.PSObject.Properties[$rel]
    if (!$entry -or $file.Length -gt 1048576 -or ($file.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
        'sha256:' + (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant() -cne $entry.Value) {
        throw 'A retained adapter component differs from its manifest.'
    }
}
$global:AreXoNWindowsCodex = @{ Native=$NativeCodex; Python=$Python; State=$state; Probe=$probe; Pin=$probePin }

function global:codex {
    $integration = $global:AreXoNWindowsCodex
    if ($args.Count -eq 0 -and $env:AREXON_NATIVE_ONLY -ne '1' -and (Get-Location).Provider.Name -eq 'FileSystem') {
        try {
            if ('sha256:' + (Get-FileHash -LiteralPath $integration.Probe -Algorithm SHA256).Hash.ToLowerInvariant() -cne $integration.Pin) {
                throw 'The installed probe changed.'
            }
            $reply = & $integration.Python -I -S -B $integration.Probe --state-dir $integration.State prepare --native $integration.Native 2>$null
            if ($LASTEXITCODE -eq 0) {
                switch (($reply | ConvertFrom-Json).status) {
                    'active' { Write-Host 'AreXoN Lite: ACTIVE' }
                    'untrusted' { Write-Host 'AreXoN Lite: INACTIVE (native project trust is absent)' }
                    'skipped' { }
                    default { Write-Host 'AreXoN Lite: INACTIVE (native Codex remains available)' }
                }
            } else { Write-Host 'AreXoN Lite: INACTIVE (native Codex remains available)' }
        } catch { Write-Host 'AreXoN Lite: INACTIVE (native Codex remains available)' }
    }
    & $integration.Native @args
}

function global:Disable-AreXoNProject {
    $integration = $global:AreXoNWindowsCodex
    if ('sha256:' + (Get-FileHash -LiteralPath $integration.Probe -Algorithm SHA256).Hash.ToLowerInvariant() -cne $integration.Pin) {
        throw 'The installed probe changed.'
    }
    & $integration.Python -I -S -B $integration.Probe --state-dir $integration.State disable-project --native $integration.Native
}
