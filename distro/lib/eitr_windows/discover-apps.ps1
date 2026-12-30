param(
    [Parameter(Mandatory = $true)]
    [string]$OutputDir,
    [Parameter(Mandatory = $true)]
    [string]$Token
)

$ErrorActionPreference = "Stop"

try {
    New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null
    $iconsDir = Join-Path $OutputDir "icons"
    New-Item -ItemType Directory -Force -Path $iconsDir | Out-Null

    Add-Type -AssemblyName System.Drawing

    $native = @"
using System;
using System.Runtime.InteropServices;
public static class EitrIconNative {
    [DllImport("shell32.dll", CharSet = CharSet.Unicode)]
    public static extern uint ExtractIconEx(string lpszFile, int nIconIndex, IntPtr[] phiconLarge, IntPtr[] phiconSmall, uint nIcons);
    [DllImport("user32.dll", SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    public static extern bool DestroyIcon(IntPtr hIcon);
}
"@
    if (-not ("EitrIconNative" -as [type])) {
        Add-Type -TypeDefinition $native
    }

    function ConvertTo-SafeSlug([string]$Name) {
        $lower = $Name.ToLowerInvariant()
        $slug = [regex]::Replace($lower, "[^a-z0-9]+", "-").Trim("-")
        if ([string]::IsNullOrWhiteSpace($slug)) { $slug = "app" }
        if ($slug.Length -gt 48) { $slug = $slug.Substring(0, 48).Trim("-") }
        return $slug
    }

    function Save-IconPng([string]$IconLocation, [string]$TargetExe, [string]$DestPath) {
        $sourcePath = $TargetExe
        $iconIndex = 0
        if (-not [string]::IsNullOrWhiteSpace($IconLocation)) {
            $parts = $IconLocation.Split(",", 2)
            $candidate = [Environment]::ExpandEnvironmentVariables($parts[0].Trim().Trim('"'))
            if (-not [string]::IsNullOrWhiteSpace($candidate) -and (Test-Path -LiteralPath $candidate -PathType Leaf)) {
                $sourcePath = $candidate
                if ($parts.Length -gt 1) {
                    [void][int]::TryParse($parts[1].Trim(), [ref]$iconIndex)
                }
            }
        }
        if ([string]::IsNullOrWhiteSpace($sourcePath) -or -not (Test-Path -LiteralPath $sourcePath -PathType Leaf)) {
            return $false
        }
        try {
            $large = New-Object IntPtr[] 1
            $small = New-Object IntPtr[] 1
            $count = [EitrIconNative]::ExtractIconEx($sourcePath, $iconIndex, $large, $small, 1)
            $handle = if ($count -gt 0 -and $large[0] -ne [IntPtr]::Zero) { $large[0] } elseif ($count -gt 0 -and $small[0] -ne [IntPtr]::Zero) { $small[0] } else { [IntPtr]::Zero }
            if ($handle -ne [IntPtr]::Zero) {
                try {
                    $icon = [System.Drawing.Icon]::FromHandle($handle)
                    $bitmap = $icon.ToBitmap()
                    $bitmap.Save($DestPath, [System.Drawing.Imaging.ImageFormat]::Png)
                    $bitmap.Dispose()
                    $icon.Dispose()
                    return $true
                } finally {
                    if ($large[0] -ne [IntPtr]::Zero) { [void][EitrIconNative]::DestroyIcon($large[0]) }
                    if ($small[0] -ne [IntPtr]::Zero) { [void][EitrIconNative]::DestroyIcon($small[0]) }
                }
            }
            $assoc = [System.Drawing.Icon]::ExtractAssociatedIcon($sourcePath)
            if ($null -ne $assoc) {
                $bitmap = $assoc.ToBitmap()
                $bitmap.Save($DestPath, [System.Drawing.Imaging.ImageFormat]::Png)
                $bitmap.Dispose()
                $assoc.Dispose()
                return $true
            }
        } catch {
            return $false
        }
        return $false
    }

    $skipPattern = "(?i)\b(uninstall|unins\d+|readme|help|documentation|manual|release notes|license|licence|website|remove|repair|modify|troubleshoot)\b"
    $shell = New-Object -ComObject WScript.Shell
    $roots = @(
        (Join-Path $env:ProgramData "Microsoft\Windows\Start Menu\Programs"),
        (Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs")
    )

    $apps = New-Object System.Collections.Generic.List[object]
    $seen = New-Object System.Collections.Generic.HashSet[string]
    $usedIcons = New-Object System.Collections.Generic.HashSet[string]

    function Reserve-IconName([string]$BaseSlug) {
        $candidate = $BaseSlug
        $suffix = 2
        while ($usedIcons.Contains($candidate)) {
            $candidate = "$BaseSlug-$suffix"
            $suffix++
        }
        [void]$usedIcons.Add($candidate)
        return "$candidate.png"
    }

    foreach ($root in $roots) {
        if (-not (Test-Path -LiteralPath $root -PathType Container)) { continue }
        Get-ChildItem -LiteralPath $root -Filter "*.lnk" -Recurse -ErrorAction SilentlyContinue | ForEach-Object {
            try {
                $link = $shell.CreateShortcut($_.FullName)
            } catch {
                return
            }
            $name = [System.IO.Path]::GetFileNameWithoutExtension($_.Name).Trim()
            $target = if ($link.TargetPath) { [Environment]::ExpandEnvironmentVariables($link.TargetPath.Trim()) } else { "" }
            if ([string]::IsNullOrWhiteSpace($name) -or [string]::IsNullOrWhiteSpace($target)) { return }
            if (-not $target.ToLowerInvariant().EndsWith(".exe")) { return }
            if (-not (Test-Path -LiteralPath $target -PathType Leaf)) { return }
            if ($name -match $skipPattern -or [System.IO.Path]::GetFileName($target) -match $skipPattern) { return }
            $key = ($name.ToLowerInvariant() + "|" + $target.ToLowerInvariant())
            if (-not $seen.Add($key)) { return }

            $iconFile = Reserve-IconName (ConvertTo-SafeSlug $name)
            $iconSaved = Save-IconPng $link.IconLocation $target (Join-Path $iconsDir $iconFile)
            $apps.Add([ordered]@{
                name = $name
                exe = $target
                args = if ($link.Arguments) { $link.Arguments.Trim() } else { "" }
                icon = if ($iconSaved) { $iconFile } else { "" }
                description = if ($link.Description) { $link.Description.Trim() } else { "" }
                source = "start_menu"
            })
        }
    }

    # Packaged apps that expose an AppExecutionAlias executable (e.g. Windows Terminal, modern Notepad/Paint).
    $windowsAppsDir = Join-Path $env:LOCALAPPDATA "Microsoft\WindowsApps"
    if (Test-Path -LiteralPath $windowsAppsDir -PathType Container) {
        $knownAliases = @(
            @{ exe = "notepad.exe"; name = "Notepad"; description = "Text editor" },
            @{ exe = "mspaint.exe"; name = "Paint"; description = "Image editor" },
            @{ exe = "wt.exe"; name = "Windows Terminal"; description = "Command-line terminal" }
        )
        foreach ($entry in $knownAliases) {
            $aliasPath = Join-Path $windowsAppsDir $entry.exe
            if (-not (Test-Path -LiteralPath $aliasPath -PathType Leaf)) { continue }
            $alreadyNamed = $false
            foreach ($existing in $apps) {
                if ($existing.name.ToLowerInvariant() -eq $entry.name.ToLowerInvariant()) { $alreadyNamed = $true; break }
            }
            if ($alreadyNamed) { continue }
            $iconFile = Reserve-IconName (ConvertTo-SafeSlug $entry.name)
            $iconSaved = Save-IconPng "" $aliasPath (Join-Path $iconsDir $iconFile)
            $apps.Add([ordered]@{
                name = $entry.name
                exe = $aliasPath
                args = ""
                icon = if ($iconSaved) { $iconFile } else { "" }
                description = $entry.description
                source = "app_alias"
            })
        }
    }

    # Built-in classic Notepad fallback so basic verification always has an app.
    $classicNotepad = Join-Path $env:SystemRoot "System32\notepad.exe"
    $hasNotepad = $false
    foreach ($existing in $apps) {
        if ($existing.name.ToLowerInvariant() -eq "notepad") { $hasNotepad = $true; break }
    }
    if (-not $hasNotepad -and (Test-Path -LiteralPath $classicNotepad -PathType Leaf)) {
        $iconFile = Reserve-IconName "notepad"
        $iconSaved = Save-IconPng "" $classicNotepad (Join-Path $iconsDir $iconFile)
        $apps.Add([ordered]@{
            name = "Notepad"
            exe = $classicNotepad
            args = ""
            icon = if ($iconSaved) { $iconFile } else { "" }
            description = "Text editor"
            source = "builtin"
        })
    }

    $payload = [ordered]@{
        version = 1
        token = $Token
        apps = $apps
    }
    $json = $payload | ConvertTo-Json -Depth 5
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    $tmpPath = Join-Path $OutputDir "apps.json.tmp"
    $finalPath = Join-Path $OutputDir "apps.json"
    [System.IO.File]::WriteAllText($tmpPath, $json, $utf8NoBom)
    Move-Item -Force -LiteralPath $tmpPath -Destination $finalPath
    [System.IO.File]::WriteAllText((Join-Path $OutputDir ("done." + $Token)), "ok`n", $utf8NoBom)
} catch {
    try {
        $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
        [System.IO.File]::WriteAllText((Join-Path $OutputDir ("error." + $Token)), $_.Exception.Message, $utf8NoBom)
    } catch {}
    exit 1
}
