# Additional, isolated full loads for the WSL2 setup. Start with both stores stopped.
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot)
foreach ($trial in 2,3) {
    foreach ($store in 'memgraph','neo4j') {
        $folder = if ($store -eq 'neo4j') { ".runtime/neo-trial-$trial" } else { ".runtime/mg-trial-$trial" }
        if (Test-Path $folder) { throw "Use a fresh trial directory for $folder" }
        $port = if ($store -eq 'neo4j') {7687} else {7688}
        $job = Start-Process wsl.exe -WindowStyle Hidden -PassThru -ArgumentList @('-d','Ubuntu','--','bash','scripts/local_db.sh',$store,$trial) -RedirectStandardOutput "$folder.log" -RedirectStandardError "$folder-error.log"
        $ready = $false
        for ($i=0; $i -lt 90; $i++) {
            Start-Sleep -Seconds 2
            if ($job.HasExited) { throw "Startup failed. Check $folder-error.log" }
            $client = [Net.Sockets.TcpClient]::new()
            try { $client.Connect('127.0.0.1',$port); $ready=$true; break } catch {} finally { $client.Dispose() }
        }
        if (!$ready) { throw "Startup timeout" }
        Start-Sleep -Seconds 3
        .\.venv\Scripts\python.exe -m scripts.load_store $store --trial $trial
        $loadExit = $LASTEXITCODE
        $pidFile = if ($store -eq 'neo4j') {'.runtime/neo/run/neo4j.pid'} else {'.runtime/mg.pid'}
        $server = [int](Get-Content $pidFile -Raw)
        $processName = (wsl.exe -d Ubuntu -- cat "/proc/$server/comm").Trim()
        if (($store -eq 'neo4j' -and $processName -eq 'java') -or ($store -eq 'memgraph' -and $processName -eq 'memgraph')) {
            wsl.exe -d Ubuntu -- kill -TERM $server
        }
        if (!$job.WaitForExit(60000)) { throw "Server shutdown timeout" }
        if ($loadExit) { throw "$store load failed" }
    }
}
