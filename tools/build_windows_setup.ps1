param(
    [Parameter(Mandatory=$true)][string] $Archive,
    [Parameter(Mandatory=$true)][string] $Output
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
if ([Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT) {
    throw 'Build the native EXE on a Windows runner.'
}
$source = [IO.Path]::GetFullPath($Archive)
$target = [IO.Path]::GetFullPath($Output)
if (!(Test-Path -LiteralPath $source -PathType Leaf) -or (Test-Path -LiteralPath $target)) {
    throw 'Use an existing verified archive and an unused output path.'
}
$compiler = Join-Path $env:SystemRoot 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (!(Test-Path -LiteralPath $compiler -PathType Leaf)) { throw 'Windows .NET Framework compiler is unavailable.' }
$sum = [IO.Path]::Combine([IO.Path]::GetTempPath(), 'arexon-payload-' + [Guid]::NewGuid().ToString('N') + '.sha256')
try {
    [IO.File]::WriteAllText($sum, (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant(),
                             [Text.Encoding]::ASCII)
    & $compiler /nologo /target:winexe /platform:x64 /optimize+ /r:System.Windows.Forms.dll /r:System.Drawing.dll `
        /r:System.IO.Compression.dll "/win32manifest:$PSScriptRoot\windows_setup.manifest" `
        "/resource:$sum,setup.sha256" "/resource:$source,setup.zip" "/out:$target" "$PSScriptRoot\windows_setup.cs"
    if ($LASTEXITCODE -ne 0) { throw 'Windows Setup compilation failed.' }
    $probe = Start-Process $target -ArgumentList '--self-check' -PassThru -Wait
    if ($probe.ExitCode -ne 0) { throw 'The packaged EXE did not verify its embedded payload.' }
    Get-FileHash -LiteralPath $target -Algorithm SHA256
} finally {
    Remove-Item -LiteralPath $sum -ErrorAction SilentlyContinue
}
