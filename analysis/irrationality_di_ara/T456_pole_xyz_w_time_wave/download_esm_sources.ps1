param(
    [int]$StartYear = 1984,
    [int]$EndYear = 2026
)

$ErrorActionPreference = 'Stop'
$root = Join-Path $PSScriptRoot 'source\esm_gfz'
$products = @(
    @{ Name = 'AAM'; Folder = 'operational_AAM'; Pattern = 'ESMGFZ_AAM_v1.0_03h_{0}.asc' },
    @{ Name = 'OAM'; Folder = 'operational_OAM'; Pattern = 'ESMGFZ_OAM_v1.0_03h_{0}.asc' },
    @{ Name = 'HAM'; Folder = 'operational_HAM'; Pattern = 'ESMGFZ_HAM_v1.2_24h_{0}.asc' }
)

foreach ($product in $products) {
    $destination = Join-Path $root $product.Name
    New-Item -ItemType Directory -Force -Path $destination | Out-Null
    foreach ($year in $StartYear..$EndYear) {
        $filename = $product.Pattern -f $year
        $output = Join-Path $destination $filename
        if (Test-Path -LiteralPath $output) {
            continue
        }
        $url = "https://rz-vm480.gfz.de/files/ESMGFZ/EAM/$($product.Folder)/$filename"
        Invoke-WebRequest -Uri $url -OutFile $output -UseBasicParsing
    }
}

Get-ChildItem -LiteralPath $root -Recurse -File |
    Sort-Object FullName |
    Select-Object FullName, Length

