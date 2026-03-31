# Deployment Script for Google Cloud Run
Write-Host "Starting deployment of Multi-Agent AI System to Google Cloud Run..."

# Ensure gcloud is installed before proceeding
if (-not (Get-Command gcloud -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: The Google Cloud CLI (gcloud) is not installed or not in your PATH." -ForegroundColor Red
    Write-Host "Please download it from: https://cloud.google.com/sdk/docs/install"
    exit 1
}

# Prompt user for project info if they want
$serviceName = "multi-agent-system"
$region = "us-central1"

Write-Host "Deploying service '$serviceName' to region '$region'..."
gcloud run deploy $serviceName --source . --allow-unauthenticated --region $region

Write-Host "Deployment initiated. Check your Google Cloud Console for the deployed URL." -ForegroundColor Green
