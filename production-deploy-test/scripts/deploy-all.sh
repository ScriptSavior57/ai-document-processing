#!/bin/bash

# Deploy All Script - Deploys both Frontend and Backend
# Usage: ./deploy-all.sh

set -e

# Disable AWS CLI pager for all commands
export AWS_PAGER=""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
PURPLE='\033[0;35m'
NC='\033[0m' # No Color

echo -e "${PURPLE}🚀 Full Stack Deployment Script${NC}"
echo "===================================="
echo ""

# Get the directory of the script
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Check if individual deployment scripts exist
if [ ! -f "$SCRIPT_DIR/backend-deploy.sh" ]; then
    echo -e "${RED}❌ backend-deploy.sh not found${NC}"
    exit 1
fi

if [ ! -f "$SCRIPT_DIR/frontend-deploy.sh" ]; then
    echo -e "${RED}❌ frontend-deploy.sh not found${NC}"
    exit 1
fi

# Deploy Backend first
echo -e "${YELLOW}📦 Step 1/2: Deploying Backend...${NC}"
echo "------------------------------------"
bash "$SCRIPT_DIR/backend-deploy.sh"

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Backend deployment failed${NC}"
    exit 1
fi

echo ""
echo -e "${YELLOW}📦 Step 2/2: Deploying Frontend...${NC}"
echo "------------------------------------"
bash "$SCRIPT_DIR/frontend-deploy.sh"

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Frontend deployment failed${NC}"
    exit 1
fi

# Load environment variables to get URLs
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

echo ""
echo -e "${GREEN}✅ Full Stack Deployment Completed Successfully!${NC}"
echo ""
echo "🌐 Application URLs:"
echo "   Frontend: ${FRONTEND_URL}"
echo "   Backend API: ${BACKEND_URL}"
echo "   API Docs: ${BACKEND_URL}docs"
echo ""
echo "📊 Monitor deployment status:"
echo "   AWS_PAGER='' aws ecs list-tasks --cluster ${ECS_CLUSTER_NAME} --region ${AWS_REGION}"
echo ""
echo -e "${YELLOW}⏳ Note: It may take 3-5 minutes for both services to be fully available.${NC}"
echo ""
echo "🧪 Test the deployment:"
echo "   curl ${BACKEND_URL}health"
echo "   curl ${FRONTEND_URL}health"
echo ""
echo -e "${PURPLE}🎉 Happy coding!${NC}" 