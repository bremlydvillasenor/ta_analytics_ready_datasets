param([string]$Server)

$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$validation = Join-Path $project 'validation'
$app = Get-AppxPackage Microsoft.MicrosoftPowerBIDesktop | Select-Object -First 1
if (-not $app) { throw 'Power BI Desktop Store installation is required for the bundled ADOMD client.' }
if (-not $Server) {
    $workspaceRoot = Join-Path $env:USERPROFILE 'Microsoft\Power BI Desktop Store App\AnalysisServicesWorkspaces'
    $portFile = Get-ChildItem -LiteralPath $workspaceRoot -Filter 'msmdsrv.port.txt' -Recurse |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (-not $portFile) { throw 'Open the project in Desktop or pass the local server with -Server.' }
    $port = [IO.File]::ReadAllText($portFile.FullName, [Text.Encoding]::Unicode).Trim()
    $Server = "localhost:$port"
}

$assembly = [Reflection.Assembly]::LoadFrom((Join-Path $app.InstallLocation 'bin\Microsoft.PowerBI.AdomdClient.dll'))
$client = $assembly.GetType('Microsoft.AnalysisServices.AdomdClient.AdomdConnection')
$connection = [Activator]::CreateInstance($client, [object[]]@("Data Source=$Server"))
$connection.Open()
try {
    $command = $connection.CreateCommand()
    $command.CommandText = Get-Content -Raw -LiteralPath (Join-Path $validation 'measure_validation_queries.dax')
    $results = @(
        $reader = $command.ExecuteReader()
        try {
            while ($reader.Read()) {
                $expected = [double]$reader[1]
                $observed = if ($reader.IsDBNull(2)) { $null } else { [double]$reader[2] }
                [pscustomobject]@{
                    test = $reader[0]
                    expected = $expected
                    observed = $observed
                    passed = $null -ne $observed -and [math]::Abs($expected - $observed) -lt 0.00001
                }
            }
        } finally { $reader.Dispose() }
    )
    $results | Export-Csv -LiteralPath (Join-Path $validation 'desktop_dax_baseline.csv') -NoTypeInformation -Encoding UTF8
    $failures = @($results | Where-Object { -not $_.passed })
    $failures | Format-Table -AutoSize
    Write-Output "$($results.Count) Desktop DAX baseline checks, $($failures.Count) failures."

    $allMeasures = @(Import-Csv -LiteralPath (Join-Path $project 'documentation\measure_catalog.csv') |
        ForEach-Object {
            $name = $_.measure_name
            $command.CommandText = "EVALUATE CALCULATETABLE(ROW(""Value"", [$name]), " +
                "DATESBETWEEN('Reporting Calendar'[Date], DATE(2026, 1, 1), DATE(2026, 6, 30)))"
            try {
                $reader = $command.ExecuteReader()
                try {
                    $value = if ($reader.Read() -and -not $reader.IsDBNull(0)) { $reader[0] } else { '' }
                    [pscustomobject]@{ measure = $name; passed = $true; value = $value; error = '' }
                } finally { $reader.Dispose() }
            } catch {
                [pscustomobject]@{ measure = $name; passed = $false; value = ''; error = $_.Exception.Message }
            }
        })
    $allMeasures | Export-Csv -LiteralPath (Join-Path $validation 'desktop_dax_measure_execution.csv') -NoTypeInformation -Encoding UTF8
    $measureErrors = @($allMeasures | Where-Object { -not $_.passed })
    $measureErrors | Format-Table -AutoSize
    Write-Output "$($allMeasures.Count) individual measures evaluated, $($measureErrors.Count) failures."
    if ($failures.Count -or $measureErrors.Count) { exit 1 }
} finally {
    $connection.Dispose()
}
