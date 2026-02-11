#!/bin/bash

# Project4 Thumbnails Import Script for LocalStack
# Usage: cd apps/backend && bash import_local_thumbnail.sh

set -euo pipefail

# Variables
# TODO: Update bucket name to AWS_S3_BUCKET_STRUCTURED_DATA var in env file
BUCKET_NAME="structured-data-bucket"
PROJECT_ID="0e379fcc-61d0-4c24-b634-8039b6d7fb37"  # Project4 ID
LOCALSTACK_ENDPOINT="http://localhost:4566"
LOCALSTACK_CONTAINER="localstack"
ZIP_FILE="project4-seeds-thumbnails.zip"
EXTRACT_DIR="app/db/seeds/project_04"
THUMBNAIL_DIR="${EXTRACT_DIR}/thumbnails"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# AWS CLI via Docker
aws_cmd() {
    docker exec "${LOCALSTACK_CONTAINER}" aws --endpoint-url=http://localhost:4566 "$@"
}

# Function to count files in LocalStack S3
count_s3_files() {
    local type=$1
    aws_cmd s3 ls "s3://${BUCKET_NAME}/${PROJECT_ID}/extracted/${type}/thumbnails/" --recursive 2>/dev/null | wc -l || echo "0"
}

# Function to delete all files in bucket for the project
delete_project_files() {
    echo -e "${YELLOW}⚠️  警告: LocalStackのバケット内のProject4データを全て削除します${NC}"
    echo -e "   バケット: ${BUCKET_NAME}"
    echo -e "   プロジェクト: ${PROJECT_ID}"
    echo ""
    read -p "続行しますか？ (yes/no): " -n 3 -r
    echo ""
    
    if [[ ! $REPLY =~ ^[Yy][Ee][Ss]$ ]]; then
        echo -e "${RED}❌ 処理を中止しました${NC}"
        exit 1
    fi
    
    echo -e "${YELLOW}🗑️  既存データ削除中...${NC}"
    aws_cmd s3 rm "s3://${BUCKET_NAME}/${PROJECT_ID}/" --recursive 2>/dev/null || true
    echo -e "${GREEN}✅ 既存データ削除完了${NC}"
}

# Function to ensure bucket exists
ensure_bucket() {
    if ! aws_cmd s3api head-bucket --bucket "${BUCKET_NAME}" 2>/dev/null; then
        echo -e "${YELLOW}⚠️  バケット ${BUCKET_NAME} が存在しません。作成します...${NC}"
        aws_cmd s3api create-bucket --bucket "${BUCKET_NAME}" --region us-east-1
        
        # Set CORS configuration
        aws_cmd s3api put-bucket-cors --bucket "${BUCKET_NAME}" --cors-configuration '{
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
        echo -e "${GREEN}✅ バケット作成完了${NC}"
    else
        echo -e "${GREEN}✅ バケット ${BUCKET_NAME} 存在確認${NC}"
    fi
}

# Function to upload single file to LocalStack container
upload_file_to_container() {
    local local_file=$1
    local s3_key=$2
    
    # Copy file to LocalStack container
    docker cp "$local_file" "${LOCALSTACK_CONTAINER}:/tmp/upload_file.png"
    
    # Upload from inside container
    aws_cmd s3 cp "/tmp/upload_file.png" "s3://${BUCKET_NAME}/${s3_key}" --quiet
    
    # Clean up temp file
    docker exec "${LOCALSTACK_CONTAINER}" rm -f "/tmp/upload_file.png" 2>/dev/null || true
}

# Function to upload files
upload_thumbnails() {
    local type=$1
    local dir="${THUMBNAIL_DIR}/${type}"
    local count=0
    local success=0
    local failed=0
    
    # Count total files
    if [ -d "$dir" ]; then
        count=$(find "$dir" -name "*.png" -type f | wc -l)
    fi
    
    if [ $count -eq 0 ]; then
        echo -e "${YELLOW}⚠️  ${type}: ファイルが見つかりません${NC}"
        return
    fi
    
    echo -e "\n${GREEN}📤 ${type} アップロード開始 (${count}ファイル)${NC}"
    
    # Upload each file
    for file in "$dir"/*.png; do
        if [ -f "$file" ]; then
            filename=$(basename "$file")
            s3_key="${PROJECT_ID}/extracted/${type}/thumbnails/${filename}"
            
            if upload_file_to_container "$file" "$s3_key"; then
                ((success++))
                echo -ne "\r  進捗: ${success}/${count} (成功: ${success}, 失敗: ${failed})"
            else
                ((failed++))
                echo -ne "\r  進捗: $((success + failed))/${count} (成功: ${success}, 失敗: ${failed})"
            fi
        fi
    done
    
    echo ""
    echo -e "  ${GREEN}✅ ${type}: 成功 ${success}/${count}${NC}"
}

# Main execution
main() {
    echo -e "${GREEN}=== Project4 Thumbnails Import Script ===${NC}"
    echo -e "LocalStack Endpoint: ${LOCALSTACK_ENDPOINT}"
    echo -e "LocalStack Container: ${LOCALSTACK_CONTAINER}"
    echo -e "バケット名: ${BUCKET_NAME}"
    echo -e "プロジェクトID: ${PROJECT_ID}"
    echo ""
    
    # Check if ZIP file exists
    if [ ! -f "${ZIP_FILE}" ]; then
        echo -e "${RED}❌ エラー: ${ZIP_FILE} が見つかりません${NC}"
        echo -e "   現在のディレクトリ: $(pwd)"
        exit 1
    fi
    
    # Delete existing data
    delete_project_files
    
    # Ensure bucket exists
    ensure_bucket
    
    # Extract ZIP file
    echo -e "\n${YELLOW}📦 ZIPファイル展開中...${NC}"
    unzip -q -o "${ZIP_FILE}" -d "${EXTRACT_DIR}"
    echo -e "${GREEN}✅ 展開完了${NC}"
    
    # Upload thumbnails by type
    for type in drawings elements figures floors rooms; do
        upload_thumbnails "$type"
    done
    
    # Show summary
    echo -e "\n${GREEN}=== アップロード完了サマリー ===${NC}"
    echo -e "プロジェクトID: ${PROJECT_ID}"
    echo -e "バケット: ${BUCKET_NAME}"
    echo ""
    
    # Count files in S3
    for type in drawings elements figures floors rooms; do
        count=$(count_s3_files "$type")
        printf "  %-10s: %3s ファイル\n" "$type" "$count"
    done
    
    echo ""
    echo -e "${GREEN}✅ 全ての処理が完了しました！${NC}"
    echo ""
    echo -e "S3パス:"
    echo -e "  s3://${BUCKET_NAME}/${PROJECT_ID}/extracted/"
    echo ""
    echo -e "LocalStack S3 Browser:"
    echo -e "  ${YELLOW}http://localhost:4566/${BUCKET_NAME}/${PROJECT_ID}/extracted/${NC}"
}

# Check if LocalStack container is running
if ! docker ps --format "table {{.Names}}" | grep -q "^${LOCALSTACK_CONTAINER}$"; then
    echo -e "${RED}❌ エラー: LocalStackコンテナ '${LOCALSTACK_CONTAINER}' が起動していません${NC}"
    echo -e "   docker-compose.local.yml でLocalStackを起動してください:"
    echo -e "   ${YELLOW}docker compose -f docker-compose.local.yml up -d localstack${NC}"
    exit 1
fi

# Run main
main 