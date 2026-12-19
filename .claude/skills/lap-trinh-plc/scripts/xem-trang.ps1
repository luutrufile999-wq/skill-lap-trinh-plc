param([string]$Pdf, [int]$From, [int]$To = 0, [string]$OutDir = $env:TEMP, [int]$Width = 1400)
# Render only the needed PDF pages to PNG (Windows.Data.Pdf, nothing to install).
# Use it when a page is an image or a table is garbled in the text copy.
# Example: powershell -NoProfile -ExecutionPolicy Bypass -File xem-trang.ps1 -Pdf "D:\tai-lieu-plc\x\file.pdf" -From 8 -To 10 -OutDir "D:\tam"
# Page numbers are PDF page order (same as tra.py). Output: <name>-p<N>.png
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Data.Pdf.PdfDocument, Windows.Data.Pdf, ContentType = WindowsRuntime]
$null = [Windows.Storage.Streams.InMemoryRandomAccessStream, Windows.Storage.Streams, ContentType = WindowsRuntime]
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
$asTaskAction = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction' })[0]
function Wait-Op($op, [Type]$t) { $task = $asTaskGeneric.MakeGenericMethod($t).Invoke($null, @($op)); $task.Wait(-1) | Out-Null; $task.Result }
function Wait-Act($op) { $task = $asTaskAction.Invoke($null, @($op)); $task.Wait(-1) | Out-Null }

if ($To -lt $From) { $To = $From }
$Pdf = [System.IO.Path]::GetFullPath($Pdf); $OutDir = [System.IO.Path]::GetFullPath($OutDir)
$file = Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($Pdf)) ([Windows.Storage.StorageFile])
$doc = Wait-Op ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($file)) ([Windows.Data.Pdf.PdfDocument])
$name = [System.IO.Path]::GetFileNameWithoutExtension($Pdf)
for ($n = $From; $n -le [Math]::Min($To, $doc.PageCount); $n++) {
  $page = $doc.GetPage($n - 1)
  $opt = New-Object Windows.Data.Pdf.PdfPageRenderOptions
  $opt.DestinationWidth = $Width
  $mem = New-Object Windows.Storage.Streams.InMemoryRandomAccessStream
  Wait-Act ($page.RenderToStreamAsync($mem, $opt))
  $path = Join-Path $OutDir "$name-p$n.png"
  $fs = [System.IO.File]::Create($path)
  $s = [System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($mem.GetInputStreamAt(0))
  $s.CopyTo($fs); $fs.Close(); $s.Dispose(); $page.Dispose()
  Write-Output $path
}
