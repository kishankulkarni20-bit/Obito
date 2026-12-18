param(
    [double]$Seconds = 15,
    [string]$SpeechModel = "base",
    [switch]$AudioTest
)

$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python)) {
    Write-Host "Creating the project virtual environment..."
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}

$requirements = Join-Path $PSScriptRoot "requirements.txt"
Write-Host "Checking and installing project packages..."
& $python -m pip install -r $requirements
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

$voiceModel = Join-Path $PSScriptRoot "models\voices\en_US-lessac-medium.onnx"
if (-not (Test-Path -LiteralPath $voiceModel)) {
    $voiceDirectory = Join-Path $PSScriptRoot "models\voices"
    Write-Host "Downloading the Piper voice model..."
    & $python -m piper_tts.download_voices en_US-lessac-medium --data-dir $voiceDirectory
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}

$secondsArgument = $Seconds.ToString(
    [Globalization.CultureInfo]::InvariantCulture
)
$appArguments = @("--seconds", $secondsArgument, "--speech-model", $SpeechModel)
if ($AudioTest) {
    $appArguments += "--audio-test"
}

Write-Host "Starting Obito..."
& $python -m app.voice.desktop @appArguments
exit $LASTEXITCODE
