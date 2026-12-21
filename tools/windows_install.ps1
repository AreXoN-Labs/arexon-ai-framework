param(
    [ValidateSet('Preflight','Install','Update','Rollback','Uninstall')][string] $Action = 'Preflight',
    [string] $Python,
    [switch] $ConfirmRemoval,
    [switch] $PayloadOnly,
    [switch] $Gui
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
trap {
    if ($Gui) {
        Add-Type -AssemblyName System.Windows.Forms
        [void][Windows.Forms.MessageBox]::Show([string] $_.Exception.Message, 'AreXoN Lite setup')
    }
    Write-Error -ErrorAction Continue $_
    exit 2
}
if ($PayloadOnly -and $Action -ne 'Uninstall') { throw 'Payload-only recovery is available for removal.' }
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

if (!$Python) {
    $choices = @(Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue |
                 ForEach-Object { $_.Source })
    $choices += (Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'Programs/Python/Python314/python.exe')
    $choices += (Join-Path ([Environment]::GetFolderPath('ProgramFiles')) 'Python314/python.exe')
    foreach ($candidate in $choices) {
        if (Test-Path -LiteralPath $candidate -PathType Leaf) {
            $candidateAuth = Get-AuthenticodeSignature -LiteralPath $candidate
            if ($candidateAuth.Status -eq 'Valid' -and
                $candidateAuth.SignerCertificate.Subject -match '(^|,\s*)O=Python Software Foundation(,|$)') {
                $Python = $candidate
                break
            }
        }
    }
    if (!$Python) { throw 'Trusted native Python was not found. Install the supported release from python.org.' }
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
$user = [Security.Principal.WindowsIdentity]::GetCurrent().User
Assert-PlainPath $state
Assert-PlainPath $PSScriptRoot
$required = @('LICENSE','src/arexon_bootstrap.py','src/arexon/contracts/__init__.py',
              'tools/lifecycle.py','tools/update_candidate.py','tools/daily.py','tools/codex_project.py',
              'tools/task_support.py','tools/project_registry.py','tools/project_memory.py',
              'tools/windows_candidate.py','tools/windows_delivery.py','tools/windows_onboarding.py',
              'tools/windows_enable_codex.ps1','tools/automatic_codex.py','src/arexon/__init__.py',
              'src/arexon/state/__init__.py','src/arexon/contracts/validation.py')
$registryPath = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\AreXoN.Lite'
$systemPowerShell = Join-Path ([Environment]::SystemDirectory) 'WindowsPowerShell\v1.0\powershell.exe'

$registration = Join-Path $state 'windows-apps-entry.json'
$registrySubkey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\AreXoN.Lite'

function Assert-RegistrationOwner {
    $key = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey($registrySubkey)
    if ($null -eq $key) { return }
    try {
        Assert-PlainPath $registration
        if (!(Test-Path -LiteralPath $registration -PathType Leaf) -or
            (Get-Item -LiteralPath $registration).Length -gt 16384) {
            throw 'The Windows Apps entry has no owned record.'
        }
        $record = Get-Content -LiteralPath $registration -Raw | ConvertFrom-Json
        $expected = @('DisplayName','Publisher','DisplayVersion','InstallLocation','AreXoNManaged','UninstallString')
        if (@($record.PSObject.Properties.Name).Count -ne $expected.Count -or
            @($key.GetValueNames()).Count -ne $expected.Count -or $key.SubKeyCount -ne 0 -or
            $record.AreXoNManaged -cne 'arexon-lite-v1' -or $record.InstallLocation -cne $state) {
            throw 'The Windows Apps entry differs from its owned record.'
        }
        foreach ($name in $expected) {
            if ($null -eq $record.PSObject.Properties[$name] -or $name -cnotin @($key.GetValueNames()) -or
                $key.GetValueKind($name) -ne [Microsoft.Win32.RegistryValueKind]::String -or
                $key.GetValue($name,$null,[Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames) -cne $record.$name) {
                throw 'The Windows Apps entry differs from its owned record.'
            }
        }
    } finally { $key.Dispose() }
}
function Publish-Registration([string] $retainedScript, [string] $Version) {
    Assert-RegistrationOwner
    $pathLiteral = $retainedScript.Replace("'", "''")
    $pythonLiteral = $Python.Replace("'", "''")
    $hash = (Get-FileHash -LiteralPath $retainedScript -Algorithm SHA256).Hash
    # The system PowerShell process checks the persistent script before running it.
    $command = '$p=''{0}''; if ((Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash -cne ''{1}'') {{ Add-Type -AssemblyName System.Windows.Forms; [void][Windows.Forms.MessageBox]::Show(''The retained installer differs from its recorded checksum.'',''AreXoN Lite setup''); exit 2 }}; & $p -Action Uninstall -Python ''{2}'' -Gui' -f $pathLiteral,$hash,$pythonLiteral
    $arguments = '"{0}" -NoProfile -WindowStyle Hidden -Command "{1}"' -f $systemPowerShell,$command
    $values = @{
        DisplayName='AreXoN Lite'; Publisher='AreXoN'; DisplayVersion=$Version;
        InstallLocation=$state; AreXoNManaged='arexon-lite-v1'; UninstallString=$arguments
    }
    if (!(Test-Path -LiteralPath $registryPath)) {
        New-Item -Path $registryPath -ErrorAction Stop > $null
    }
    foreach ($item in $values.GetEnumerator()) {
        Set-ItemProperty -LiteralPath $registryPath -Name $item.Key -Value $item.Value
    }
    Assert-PlainPath $registration
    $tempRecord = Join-Path $state ('.registration-' + [Guid]::NewGuid().ToString('N'))
    try {
        [IO.File]::WriteAllText($tempRecord, ($values | ConvertTo-Json -Compress))
        if (Test-Path -LiteralPath $registration) {
            [IO.File]::Replace($tempRecord,$registration,$null)
        } else {
            [IO.File]::Move($tempRecord,$registration)
        }
    } finally {
        if (Test-Path -LiteralPath $tempRecord) { Remove-Item -LiteralPath $tempRecord }
    }
    Assert-RegistrationOwner
}
function Run-Delivery([string] $Root, [string[]] $Arguments) {
    & $Python -I -S -B (Join-Path $Root 'adapter/tools/windows_delivery.py') --state-dir $state @Arguments
    if ($LASTEXITCODE -ne 0) { throw 'The shared candidate lifecycle stopped. Review the reported state before retrying.' }
}
function Verified-Manifest([string] $Root, [switch] $LegacyMaintenance) {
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
        $pin = $manifest.adapter.PSObject.Properties[$rel]
        if ($LegacyMaintenance -and !$pin -and $rel -in @('tools/windows_onboarding.py','tools/windows_enable_codex.ps1','tools/automatic_codex.py')) { continue }
        if (!$pin) { throw 'Required adapter component is absent from the manifest.' }
        Verified-File (Join-Path $Root "adapter/$rel") $pin.Value
    }
    return $manifest
}
if ($Action -in @('Preflight','Install','Update')) {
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
    if ($Action -notin @('Install','Update')) { throw 'No Windows installation exists.' }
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
    if (!$PayloadOnly) { Assert-RegistrationOwner }
    if ($Action -eq 'Uninstall') {
        Write-Output "Owned application scope: $state"
        if ($Gui -and !$ConfirmRemoval) {
            Add-Type -AssemblyName System.Windows.Forms
            $message = 'Remove the AreXoN Lite application and keep project data and configuration?'
            if ($PayloadOnly) { $message += ' The Windows Settings entry will be kept for manual reconciliation.' }
            $choice = [Windows.Forms.MessageBox]::Show(
                $message,
                'AreXoN Lite setup', [Windows.Forms.MessageBoxButtons]::OKCancel,
                [Windows.Forms.MessageBoxIcon]::Question, [Windows.Forms.MessageBoxDefaultButton]::Button2)
            if ($choice -ne [Windows.Forms.DialogResult]::OK) { return }
        } elseif (!$ConfirmRemoval) {
            throw 'Review the scope, then repeat with -ConfirmRemoval if removal is intended.'
        }
        if (@(Get-CimInstance Win32_Process | Where-Object {
            $_.ProcessId -ne $PID -and $_.CommandLine -and (
                $_.CommandLine.IndexOf("$state\app\", [StringComparison]::OrdinalIgnoreCase) -ge 0 -or
                $_.CommandLine.IndexOf("$state\versions\", [StringComparison]::OrdinalIgnoreCase) -ge 0 -or
                ($_.CommandLine.IndexOf("$state\launchers\", [StringComparison]::OrdinalIgnoreCase) -ge 0 -and
                 $_.CommandLine -match '\s+mcp\s+--project\s'))
        }).Count) { throw 'Close sessions using this installation before removing it.' }
        $retained = Verified-Manifest $PSScriptRoot -LegacyMaintenance
        Run-Delivery $PSScriptRoot @('uninstall')
        $finished = 'AreXoN Lite was removed. Project data and configuration were kept.'
        if ($PayloadOnly) {
            $finished += ' The Windows Settings entry was kept for manual reconciliation.'
            Write-Output $finished
        } else {
            Assert-RegistrationOwner
            if (Test-Path -LiteralPath $registryPath) { Remove-Item -LiteralPath $registryPath }
            if (Test-Path -LiteralPath $registration) { Remove-Item -LiteralPath $registration }
        }
        if ($Gui) { [void][Windows.Forms.MessageBox]::Show($finished, 'AreXoN Lite setup') }
    } elseif ($Action -eq 'Rollback') {
        $retained = Verified-Manifest $PSScriptRoot -LegacyMaintenance
        Run-Delivery $PSScriptRoot @('rollback')
    } else {
        $launchers = Join-Path $state 'launchers'
        Assert-PlainPath $launchers
        [void][IO.Directory]::CreateDirectory($launchers)
        $backup = Join-Path $launchers $manifest.sha256.Substring(7,24)
        Assert-PlainPath $backup
        if (Test-Path -LiteralPath $backup) {
            $retained = Verified-Manifest $backup
            if ($retained.sha256 -cne $manifest.sha256 -or $retained.source -cne $manifest.source) {
                throw 'The retained setup identity differs.'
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
        $retainedEntry = Join-Path $backup 'Uninstall.ps1'
        Assert-PlainPath $retainedEntry
        if ((Get-FileHash -LiteralPath $retainedEntry).Hash -cne (Get-FileHash -LiteralPath $PSCommandPath).Hash) {
            throw 'The retained maintenance script differs from the verified setup.'
        }
        Run-Delivery $backup @('--bundle',$PSScriptRoot,$Action.ToLowerInvariant())
        try {
            Publish-Registration $retainedEntry $manifest.version
        } catch {
            throw "PARTIAL: the application was selected but its Windows Apps entry could not be published. The retained entry is at $retainedEntry."
        }
        Write-Output "Retained maintenance entry: $retainedEntry"
        Write-Output "Optional Windows PowerShell integration: $(Join-Path $backup 'adapter/tools/windows_enable_codex.ps1')"
    }
} finally {
    $lock.Dispose()
}
