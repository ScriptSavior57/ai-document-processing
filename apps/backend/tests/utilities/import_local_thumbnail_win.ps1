# Project4 Thumbnails Import Script for LocalStack (Windows PowerShell)
# Usage: cd apps/backend && .\import_local_thumbnail.ps1

param()

# Set error handling
$ErrorActionPreference = "Stop"

# Variables
# TODO: Update bucket name to AWS_S3_BUCKET_STRUCTURED_DATA var in env file
$BUCKET_NAME = "dev-app-structured-data"
$PROJECT_ID = "0e379fcc-61d0-4c24-b634-8039b6d7fb37"  # Project4 ID
$LOCALSTACK_ENDPOINT = "http://localhost:4566"
$LOCALSTACK_CONTAINER = "localstack"
$ZIP_FILE = "project4-seeds-thumbnails.zip"
$EXTRACT_DIR = "app/db/seeds/project_04"
$THUMBNAIL_DIR = Join-Path $EXTRACT_DIR "thumbnails"

# Function to execute AWS CLI via Docker
function Invoke-AwsCommand {
    param([string[]]$Arguments)
    $cmd = "docker exec $LOCALSTACK_CONTAINER aws --endpoint-url=http://localhost:4566 $($Arguments -join ' ')"
    return Invoke-Expression $cmd
}

# Function to count files in LocalStack S3
function Get-S3FileCount {
    param([string]$Type)
    try {
        $result = Invoke-AwsCommand @("s3", "ls", "s3://$BUCKET_NAME/$PROJECT_ID/extracted/$Type/thumbnails/", "--recursive")
        if ($result) {
            return ($result | Measure-Object).Count
        }
        return 0
    }
    catch {
        return 0
    }
}

# Function to delete all files in bucket for the project
function Remove-ProjectFiles {
    Write-Host "Warning: Deleting all Project4 data in LocalStack bucket" -ForegroundColor Yellow
    Write-Host "   Bucket: $BUCKET_NAME"
    Write-Host "   Project: $PROJECT_ID"
    Write-Host ""
    
    $confirmation = Read-Host "Continue? (yes/no)"
    if ($confirmation -ne "yes") {
        Write-Host "Operation cancelled" -ForegroundColor Red
        exit 1
    }
    
    Write-Host "Deleting existing data..." -ForegroundColor Yellow
    try {
        Invoke-AwsCommand @("s3", "rm", "s3://$BUCKET_NAME/$PROJECT_ID/", "--recursive")
    }
    catch {
        # Ignore errors if no files exist
    }
    Write-Host "Existing data deleted" -ForegroundColor Green
}

# Function to ensure bucket exists
function Initialize-Bucket {
    try {
        Invoke-AwsCommand @("s3api", "head-bucket", "--bucket", $BUCKET_NAME)
        Write-Host "Bucket $BUCKET_NAME exists" -ForegroundColor Green
    }
    catch {
        Write-Host "Bucket $BUCKET_NAME does not exist. Creating..." -ForegroundColor Yellow
        
        try {
            Invoke-AwsCommand @("s3api", "create-bucket", "--bucket", $BUCKET_NAME, "--region", "us-east-1")
            
            # Set CORS configuration
            $corsConfig = '{
    "CORSRules": [
        {
            "AllowedHeaders": ["*"],
            "AllowedMethods": ["GET", "PUT", "POST", "DELETE", "HEAD"],
            "AllowedOrigins": ["*"],
            "ExposeHeaders": ["ETag", "x-amz-server-side-encryption", "x-amz-request-id", "x-amz-id-2"],
            "MaxAgeSeconds": 3000
        }
    ]
}'
            
            $corsFile = "cors-config.json"
            $corsConfig | Out-File -FilePath $corsFile -Encoding utf8
            Invoke-AwsCommand @("s3api", "put-bucket-cors", "--bucket", $BUCKET_NAME, "--cors-configuration", "file://$corsFile")
            Remove-Item $corsFile
            
            Write-Host "Bucket created successfully" -ForegroundColor Green
        }
        catch {
            Write-Host "Error creating bucket: $($_.Exception.Message)" -ForegroundColor Red
            exit 1
        }
    }
}

# Function to upload single file to LocalStack container
function Copy-FileToContainer {
    param(
        [string]$LocalFile,
        [string]$S3Key
    )
    
    try {
        # Copy file to LocalStack container
        docker cp "$LocalFile" ($LOCALSTACK_CONTAINER + ":/tmp/upload_file.png")
        if ($LASTEXITCODE -ne 0) {
            throw "Docker cp failed with exit code $LASTEXITCODE"
        }
        
        # Upload from inside container
        Invoke-AwsCommand @("s3", "cp", "/tmp/upload_file.png", "s3://$BUCKET_NAME/$S3Key", "--quiet")
        if ($LASTEXITCODE -ne 0) {
            throw "S3 upload failed with exit code $LASTEXITCODE"
        }
        
        # Clean up temp file
        docker exec $LOCALSTACK_CONTAINER rm -f "/tmp/upload_file.png" 2>$null
        
        return $true
    }
    catch {
        Write-Host ("Error uploading " + $LocalFile + ": " + $_.Exception.Message) -ForegroundColor Red
        return $false
    }
}

# Function to upload files
function Copy-Thumbnails {
    param([string]$Type)
    
    $dir = Join-Path $THUMBNAIL_DIR $Type
    $count = 0
    $success = 0
    $failed = 0
    
    # Count total files
    if (Test-Path $dir) {
        $files = Get-ChildItem -Path $dir -Filter "*.png" -File
        $count = $files.Count
    }
    
    if ($count -eq 0) {
        Write-Host "Warning: $Type - No files found" -ForegroundColor Yellow
        return
    }
    
    Write-Host ""
    Write-Host "Uploading $Type ($count files)" -ForegroundColor Green
    
    # Upload each file
    foreach ($file in $files) {
        $filename = $file.Name
        $s3Key = "$PROJECT_ID/extracted/$Type/thumbnails/$filename"
        
        if (Copy-FileToContainer $file.FullName $s3Key) {
            $success++
        } else {
            $failed++
        }
        
        Write-Host "`r   Progress: $($success + $failed)/$count (Success: $success, Failed: $failed)" -NoNewline -ForegroundColor Cyan
    }
    
    Write-Host ""
    Write-Host "  Success: $Type - $success/$count" -ForegroundColor Green
}

# Main execution
function Main {
    Write-Host "=== Project4 Thumbnails Import Script ===" -ForegroundColor Green
    Write-Host "LocalStack Endpoint: $LOCALSTACK_ENDPOINT"
    Write-Host "LocalStack Container: $LOCALSTACK_CONTAINER"
    Write-Host "Bucket Name: $BUCKET_NAME"
    Write-Host "Project ID: $PROJECT_ID"
    Write-Host ""
    
    # Check if ZIP file exists
    if (-not (Test-Path $ZIP_FILE)) {
        Write-Host "Error: $ZIP_FILE not found" -ForegroundColor Red
        Write-Host "   Current directory: $(Get-Location)"
        exit 1
    }
    
    # Delete existing data
    Remove-ProjectFiles
    
    # Ensure bucket exists
    Initialize-Bucket
    
    # Extract ZIP file
    Write-Host ""
    Write-Host "Extracting ZIP file..." -ForegroundColor Yellow
    
    # Remove existing extract directory if it exists
    if (Test-Path $EXTRACT_DIR) {
        Remove-Item -Path $EXTRACT_DIR -Recurse -Force
    }
    
    # Extract ZIP file using PowerShell
    Expand-Archive -Path $ZIP_FILE -DestinationPath $EXTRACT_DIR -Force
    Write-Host "Extraction complete" -ForegroundColor Green
    
    # Upload thumbnails by type
    $types = @("drawings", "elements", "figures", "floors", "rooms")
    foreach ($type in $types) {
        Copy-Thumbnails $type
    }
    
    # Show summary
    Write-Host ""
    Write-Host "=== Upload Complete Summary ===" -ForegroundColor Green
    Write-Host "Project ID: $PROJECT_ID"
    Write-Host "Bucket: $BUCKET_NAME"
    Write-Host ""
    
    # Count files in S3
    foreach ($type in $types) {
        $count = Get-S3FileCount $type
        Write-Host "  $($type.PadRight(10)): $($count.ToString().PadLeft(3)) files"
    }
    
    Write-Host ""
    Write-Host "All processes completed!" -ForegroundColor Green
    Write-Host ""
    Write-Host "S3 Path:"
    Write-Host "  s3://$BUCKET_NAME/$PROJECT_ID/extracted/"
    Write-Host ""
    Write-Host "LocalStack S3 Browser:"
    Write-Host "  http://localhost:4566/$BUCKET_NAME/$PROJECT_ID/extracted/" -ForegroundColor Yellow
}

# Check if LocalStack container is running
try {
    $containers = docker ps --format "table {{.Names}}" | Select-String "^$LOCALSTACK_CONTAINER$"
    if (-not $containers) {
        Write-Host "Error: LocalStack container '$LOCALSTACK_CONTAINER' is not running" -ForegroundColor Red
        Write-Host "   Please start LocalStack using docker-compose.local.yml:"
        Write-Host "   docker compose -f docker-compose.local.yml up -d localstack" -ForegroundColor Yellow
        exit 1
    }
}
catch {
    Write-Host "Error: Docker command not found" -ForegroundColor Red
    exit 1
}

# Run main
Main 