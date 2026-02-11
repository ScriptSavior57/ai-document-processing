#!/bin/bash

# Local Test Script - Test Docker builds locally
# Usage: ./test-local.sh

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}🧪 Testing Docker builds locally...${NC}"
echo ""

# Test Backend build
echo -e "${YELLOW}📦 Building Backend...${NC}"
cd backend
docker build -t backend-test .
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Backend build successful${NC}"
else
    echo -e "${RED}❌ Backend build failed${NC}"
    exit 1
fi
cd ..

# Test Frontend build
echo -e "${YELLOW}📦 Building Frontend...${NC}"
cd frontend
docker build -t frontend-test .
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Frontend build successful${NC}"
else
    echo -e "${RED}❌ Frontend build failed${NC}"
    exit 1
fi
cd ..

echo ""
echo -e "${GREEN}✅ All builds successful!${NC}"
echo ""
echo "You can now run the deployment scripts:"
echo "  ./scripts/deploy-all.sh"
echo ""
echo "Or test locally with:"
echo "  docker run -p 8080:80 frontend-test"
echo "  docker run -p 8000:8000 backend-test" 