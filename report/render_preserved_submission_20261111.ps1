$ErrorActionPreference = 'Stop'
$dir = Join-Path $PSScriptRoot 'submission_preserved_solar_20261111_01'
$word = $null
$records = @()
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $word.AutomationSecurity = 3
    foreach ($name in @('main_report_solar_preserved_english_figure','supplementary_analysis_codex','submission_main_and_codex_supplement')) {
        $doc = $null
        $docPath = [IO.Path]::GetFullPath((Join-Path $dir ($name + '.docx')))
        $pdfPath = [IO.Path]::GetFullPath((Join-Path $dir ($name + '.pdf')))
        if (Test-Path -LiteralPath $pdfPath) { throw 'Existing PDF will not be overwritten.' }
        try {
            $doc = $word.Documents.Open($docPath, $false, $true, $false)
            $doc.Repaginate()
            $pages = $doc.ComputeStatistics(2)
            $doc.ExportAsFixedFormat($pdfPath, 17)
            $records += @{ document=$name; pages=$pages; renderer='Microsoft Word COM'; word_version=$word.Version; rendered_at_utc=[DateTime]::UtcNow.ToString('o') }
        } finally {
            if ($null -ne $doc) { $doc.Close(0); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($doc) }
        }
    }
    $records | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $dir 'word_render_records.json') -Encoding UTF8
    $records | ConvertTo-Json
} finally {
    if ($null -ne $word) { $word.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($word) }
}
