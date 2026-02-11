#!/bin/bash

# Backend Deployment Script
# Usage: ./backend-deploy.sh

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚀 Backend Deployment Script${NC}"
echo "================================"

# Disable AWS CLI pager
export AWS_PAGER=""

# Check if using AWS Profile
if [ -n "$AWS_PROFILE" ]; then
    echo "📋 Using AWS Profile: $AWS_PROFILE"
    AWS_CLI_OPTS="--profile $AWS_PROFILE"
else
    # Load environment variables from .env file
    if [ -f .env ]; then
        echo "📋 Loading credentials from .env file..."
        export $(cat .env | grep -v '^#' | xargs)
    else
        echo -e "${YELLOW}⚠️  No .env file found. Please create one from env.example${NC}"
        echo "   cp env.example .env"
        echo "   Then add your AWS credentials to .env"
        exit 1
    fi

    # Check if AWS credentials are set
    if [ -z "$AWS_ACCESS_KEY_ID" ] || [ -z "$AWS_SECRET_ACCESS_KEY" ]; then
        echo -e "${RED}❌ AWS credentials not found in .env file${NC}"
        echo "Please add the following to your .env file:"
        echo "AWS_ACCESS_KEY_ID=your_access_key_here"
        echo "AWS_SECRET_ACCESS_KEY=your_secret_key_here"
        exit 1
    fi

    # Export AWS credentials for this session
    export AWS_ACCESS_KEY_ID
    export AWS_SECRET_ACCESS_KEY
    AWS_CLI_OPTS=""
fi

export AWS_DEFAULT_REGION="${AWS_REGION:-ap-northeast-1}"

# Test AWS connection
echo "🔐 Testing AWS connection..."
aws sts get-caller-identity $AWS_CLI_OPTS --no-cli-pager

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to authenticate with AWS${NC}"
    exit 1
fi

echo -e "${GREEN}✅ AWS authentication successful!${NC}"
echo ""

# Deploy Backend
echo "📦 Building Backend Docker image..."
cd backend

# Build with platform specification for ECS Fargate compatibility
docker build --platform linux/amd64 -t ${ECR_REGISTRY}/${ECR_BACKEND_REPO}:${IMAGE_TAG} .

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Docker build failed${NC}"
    exit 1
fi

echo "🔐 Logging in to ECR..."
aws ecr get-login-password --region ${AWS_REGION} $AWS_CLI_OPTS --no-cli-pager | docker login --username AWS --password-stdin ${ECR_REGISTRY}

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ ECR login failed${NC}"
    exit 1
fi

echo "⬆️  Pushing image to ECR..."
docker push ${ECR_REGISTRY}/${ECR_BACKEND_REPO}:${IMAGE_TAG}

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to push image to ECR${NC}"
    exit 1
fi

echo "🔄 Updating ECS service..."
aws ecs update-service \
    --cluster ${ECS_CLUSTER_NAME} \
    --service ${ECS_BACKEND_SERVICE} \
    --force-new-deployment \
    --region ${AWS_REGION} \
    $AWS_CLI_OPTS \
    --no-cli-pager

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to update ECS service${NC}"
    exit 1
fi

cd ..

echo ""
echo -e "${GREEN}✅ Backend deployment completed successfully!${NC}"
echo ""
echo "🌐 Backend API URL: ${BACKEND_URL}"
echo "📚 API Documentation: ${BACKEND_URL}docs"
echo ""
echo "📊 Check deployment status:"
echo "   AWS_PAGER='' aws ecs describe-services --cluster ${ECS_CLUSTER_NAME} --services ${ECS_BACKEND_SERVICE} --region ${AWS_REGION} $AWS_CLI_OPTS"
echo ""
echo -e "${YELLOW}⏳ Note: It may take a few minutes for the new deployment to be fully available.${NC}" 