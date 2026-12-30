$ErrorActionPreference = 'Stop'
$queue = Join-Path $PSScriptRoot 'launch'
$session = (Get-Process -Id $PID).SessionId
$idle = [Diagnostics.Stopwatch]::StartNew()

function Start-RequestedApp($file) {
    $token = $file.BaseName
    $claim = $file.FullName + '.running'
    # A timeout can withdraw a request. Only the winner of the rename may run it.
    try { [IO.File]::Move($file.FullName, $claim) } catch { return }
    try {
        if ($token -cnotmatch '^[a-f0-9]{32}$' -or $file.Length -gt 262144) { return }
        $request = [IO.File]::ReadAllText($claim) | ConvertFrom-Json
        if ($request.token -isnot [string] -or $request.token -cne $token -or
            $request.exe -isnot [string] -or $request.args -isnot [string] -or
            $request.exe -notmatch '^(?:[a-z]:\\|\\\\tsclient\\[^\\]+\\).+\.exe\z' -or
            $request.exe -match '[\x00-\x1f"]' -or $request.args -match '[\x00-\x1f]') { return }
        if ($request.args.Length) {
            Start-Process -FilePath $request.exe -ArgumentList $request.args
        } else {
            Start-Process -FilePath $request.exe
        }
        $idle.Restart()
        [IO.File]::WriteAllText((Join-Path $queue "$token.ack"), $token)
    } catch {
        # A bad request or a missing executable must not end the other apps.
    } finally {
        Remove-Item -LiteralPath $claim -Force -ErrorAction SilentlyContinue
    }
}

while ($idle.Elapsed.TotalSeconds -lt 15) {
    Get-ChildItem -LiteralPath $queue -Filter '*.json' -File -ErrorAction SilentlyContinue |
        ForEach-Object { Start-RequestedApp $_ }
    if (Get-Process -ErrorAction SilentlyContinue | Where-Object {
        $_.Id -ne $PID -and $_.SessionId -eq $session -and $_.MainWindowHandle -ne 0
    } | Select-Object -First 1) { $idle.Restart() }
    Start-Sleep -Milliseconds 250
}
