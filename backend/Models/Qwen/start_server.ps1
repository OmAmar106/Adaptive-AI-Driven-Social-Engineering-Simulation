param(
    [int]$Port = 8081,
    [int]$ContextSize = 2048,
    [string]$ModelPath = ""
)

if (-not $ModelPath) {
    $fineTunedModel = Join-Path $PSScriptRoot "models\qwen3-email-q4_k_m.gguf"
    if (Test-Path -LiteralPath $fineTunedModel) {
        $ModelPath = $fineTunedModel
    }
}

$server = Get-Command llama-server -ErrorAction SilentlyContinue

if ($server) {
    $serverPath = $server.Source
} else {
    $packageRoot = Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Packages"
    $serverPath = Get-ChildItem $packageRoot -Filter "llama-server.exe" -Recurse -ErrorAction SilentlyContinue |
        Where-Object { $_.FullName -like "*ggml.llamacpp*" } |
        Select-Object -First 1 -ExpandProperty FullName
}

if (-not $serverPath) {
    throw "llama-server was not found. Install it with: winget install --id ggml.llamacpp --exact"
}

$commonArguments = @(
    "--ctx-size", $ContextSize,
    "--n-gpu-layers", 99,
    "--host", "127.0.0.1",
    "--port", $Port
)

if ($ModelPath) {
    $resolvedModel = Resolve-Path -LiteralPath $ModelPath -ErrorAction Stop
    & $serverPath --model $resolvedModel.Path @commonArguments
} else {
    & $serverPath `
        --hf-repo "unsloth/Qwen3-0.6B-GGUF:Q4_K_M" `
        @commonArguments
}
