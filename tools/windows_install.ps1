param(
    [ValidateSet('Preflight','Install','Uninstall')][string] $Action = 'Preflight',
    [Parameter(Mandatory=$true)][string] $Python,
    [switch] $ConfirmRemoval
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
if ([Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT -or
    $env:PROCESSOR_ARCHITECTURE -ne 'AMD64' -or $PSVersionTable.PSEdition -ne 'Desktop') {
    throw 'Use this candidate on native Windows x64.'
}
# Verify the OS-visible processor rather than trusting a process under emulation.
$processors = @(Get-CimInstance -ClassName Win32_Processor -Property Architecture)
if ($processors.Count -eq 0 -or @($processors | Where-Object { $_.Architecture -ne 9 }).Count) {
    throw 'A native x64 host could not be established.'
}

function Assert-PlainPath([string] $Path) {
    $part = [IO.Path]::GetFullPath($Path)
    if ($part -notmatch '^[A-Za-z]:\\' -or
        [IO.DriveInfo]::new($part.Substring(0, 3)).DriveFormat -ne 'NTFS' -or
        [IO.DriveInfo]::new($part.Substring(0, 3)).DriveType -ne [IO.DriveType]::Fixed) {
        throw 'Only an ordinary fixed local NTFS path is admitted.'
    }
    while ($part) {
        if (Test-Path -LiteralPath $part) {
            $item = Get-Item -LiteralPath $part -Force
            if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
                throw 'Referenced path contains a reparse point.'
            }
        }
        $part = [IO.Path]::GetDirectoryName($part)
    }
}
function Assert-Private([string] $Path) {
    Assert-PlainPath $Path
    $acl = Get-Acl -LiteralPath $Path
    if ($acl.GetOwner([Security.Principal.SecurityIdentifier]) -ne $user -or
        !$acl.AreAccessRulesProtected) {
        throw 'The target does not have the expected private ownership and ACL.'
    }
    $rules = @($acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier]))
    if ($rules.Count -ne 1 -or $rules[0].IdentityReference -ne $user -or
        $rules[0].AccessControlType -ne [Security.AccessControl.AccessControlType]::Allow -or
        $rules[0].FileSystemRights -ne [Security.AccessControl.FileSystemRights]::FullControl -or
        $rules[0].InheritanceFlags -ne ([Security.AccessControl.InheritanceFlags]::ContainerInherit -bor [Security.AccessControl.InheritanceFlags]::ObjectInherit)) {
        throw 'The target does not have the expected private access rule.'
    }
}
function Verified-File([string] $Path, [string] $Expected) {
    Assert-PlainPath $Path
    $item = Get-Item -LiteralPath $Path -Force
    if ($item.PSIsContainer -or $item.Length -gt 8388608 -or
        $Expected -notmatch '^sha256:[a-f0-9]{64}$' -or
        (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() -ne $Expected.Substring(7)) {
        throw 'A file is outside the verified intake inventory.'
    }
}
function Run-Lifecycle([string] $Root, [string[]] $Arguments) {
    & $Python -I -S -B (Join-Path $Root 'adapter/tools/lifecycle.py') @Arguments
    if ($LASTEXITCODE -ne 0) { throw 'The shared owned lifecycle did not complete.' }
}

$Python = [IO.Path]::GetFullPath($Python)
Assert-PlainPath $Python
$auth = Get-AuthenticodeSignature -LiteralPath $Python
if ($auth.Status -ne 'Valid' -or $auth.SignerCertificate.Subject -notmatch '(^|,\s*)O=Python Software Foundation(,|$)') {
    throw 'Select a trusted Python Software Foundation x64 interpreter.'
}
$probe = 'import platform,sqlite3,sys; assert platform.machine().lower()=="amd64" and sqlite3.sqlite_version_info>=(3,51,3); assert sys.flags.isolated and sys.flags.no_site'
& $Python -I -S -B -c $probe
if ($LASTEXITCODE -ne 0) { throw 'Required native Python or SQLite unavailable.' }

$base = [Environment]::GetFolderPath([Environment+SpecialFolder]::LocalApplicationData)
$state = Join-Path $base 'AreXoN-Lite'
$app = Join-Path $state 'app'
$backup = Join-Path $state 'installer'
$user = [Security.Principal.WindowsIdentity]::GetCurrent().User
Assert-PlainPath $state
Assert-PlainPath $PSScriptRoot
$required = @('LICENSE','src/arexon_bootstrap.py','src/arexon/contracts/__init__.py','tools/lifecycle.py')
function Verified-Manifest([string] $Root) {
    $manifestPath = Join-Path $Root 'bundle.json'
    Assert-PlainPath $manifestPath
    if ((Get-Item -LiteralPath $manifestPath).Length -gt 131072) { throw 'Oversized bundle manifest.' }
    $manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
    if ($manifest.target -cne 'windows-amd64' -or
        $manifest.wheel -cnotmatch '^arexon_ai_framework-[A-Za-z0-9.+]+-py3-none-any\.whl$' -or
        $manifest.sha256 -cnotmatch '^sha256:[a-f0-9]{64}$') {
        throw 'Unexpected Windows bundle identity.'
    }
    foreach ($rel in $required) {
        Verified-File (Join-Path $Root "adapter/$rel") $manifest.adapter.PSObject.Properties[$rel].Value
    }
    return $manifest
}
if ($Action -ne 'Uninstall') {
    $manifest = Verified-Manifest $PSScriptRoot
    $wheel = Join-Path $PSScriptRoot $manifest.wheel
    Verified-File $wheel $manifest.sha256
    if ([IO.DriveInfo]::new([IO.Path]::GetPathRoot($base)).AvailableFreeSpace -lt (30GB + 128MB)) {
        throw 'The operation would leave too little free space.'
    }
}
if ($Action -eq 'Preflight') {
    $target = $state
    if (Test-Path -LiteralPath $state) {
        Assert-Private $state
        $target = Join-Path $state ('.preflight-' + [Guid]::NewGuid().ToString('N'))
    }
    Run-Lifecycle $PSScriptRoot @('preflight','--wheel',$wheel,'--target',$target,
                               '--sha256',$manifest.sha256,'--payload-profile','daily-local')
    Write-Output 'Windows candidate, trusted runtime and package inputs checked. No files written.'
    return
}

if (!(Test-Path -LiteralPath $state)) {
    if ($Action -eq 'Uninstall') { throw 'No Windows installation exists.' }
    $acl = New-Object Security.AccessControl.DirectorySecurity
    $acl.SetOwner($user)
    $acl.SetAccessRuleProtection($true,$false)
    $inherit = [Security.AccessControl.InheritanceFlags]::ContainerInherit -bor [Security.AccessControl.InheritanceFlags]::ObjectInherit
    $rule = [Security.AccessControl.FileSystemAccessRule]::new(
        $user, [Security.AccessControl.FileSystemRights]::FullControl, $inherit,
        [Security.AccessControl.PropagationFlags]::None, [Security.AccessControl.AccessControlType]::Allow
    )
    $acl.AddAccessRule($rule)
    [void][IO.Directory]::CreateDirectory($state,$acl)
}
Assert-Private $state
$lockPath = Join-Path $state 'lifecycle.lock'
Assert-PlainPath $lockPath
$lock = [IO.File]::Open($lockPath,'OpenOrCreate','ReadWrite','None')
try {
    if ($Action -eq 'Uninstall') {
        Write-Output "Owned application scope: $app"
        if (!$ConfirmRemoval) { throw 'Previewed scope is the owned app only. Repeat with -ConfirmRemoval to remove it.' }
        if (@(Get-CimInstance Win32_Process | Where-Object {
            $_.ProcessId -ne $PID -and $_.CommandLine -and $_.CommandLine.IndexOf(
                "$app\", [StringComparison]::OrdinalIgnoreCase) -ge 0
        }).Count) { throw 'Close sessions using this installation before removing it.' }
        $retained = Verified-Manifest $backup
        $installReceipt = Join-Path $app '.arexon-receipt.json'
        Assert-PlainPath $installReceipt
        if ((Get-Item -LiteralPath $installReceipt).Length -gt 1048576 -or
            (Get-Content -LiteralPath $installReceipt -Raw | ConvertFrom-Json).artifact_digest -cne $retained.sha256) {
            throw 'The retained adapter differs from the application receipt.'
        }
        Run-Lifecycle $backup @('uninstall','--target',$app)
    } else {
        if (Test-Path -LiteralPath $app) {
            throw 'The managed application target already exists.'
        }
        if (Test-Path -LiteralPath $backup) {
            $retained = Verified-Manifest $backup
            if ($retained.sha256 -cne $manifest.sha256) {
                throw 'This Windows candidate supports reinstalling its original wheel, not switching versions.'
            }
        } else {
            [void][IO.Directory]::CreateDirectory($backup)
            foreach ($rel in $required) {
                $destination = Join-Path $backup "adapter/$rel"
                [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($destination))
                Copy-Item -LiteralPath (Join-Path $PSScriptRoot "adapter/$rel") -Destination $destination
                Verified-File $destination $manifest.adapter.PSObject.Properties[$rel].Value
            }
            Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'bundle.json') -Destination (Join-Path $backup 'bundle.json')
            Copy-Item -LiteralPath $PSCommandPath -Destination (Join-Path $backup 'Uninstall.ps1')
        }
        Run-Lifecycle $backup @('install','--wheel',$wheel,'--target',$app,'--sha256',$manifest.sha256,
                               '--payload-profile','daily-local','--verify-startup')
        Write-Output "Retained uninstaller: $(Join-Path $backup 'Uninstall.ps1')"
    }
} finally {
    $lock.Dispose()
}
