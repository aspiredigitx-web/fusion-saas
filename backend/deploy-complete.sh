#!/bin/bash

# Complete Deployment Script for Fusion SaaS Backend
# This script handles the entire deployment process

set -e

echo "🚀 Starting Complete Fusion SaaS Backend Deployment..."
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo -e "${RED}Please run as root or with sudo${NC}"
    exit 1
fi

REPO_DIR="/opt/fusion-saas"
BACKEND_DIR="$REPO_DIR/backend"

# Step 1: Navigate to backend directory
echo -e "${BLUE}📁 Step 1: Navigating to backend directory...${NC}"
if [ ! -d "$BACKEND_DIR" ]; then
    echo -e "${RED}Error: Backend directory not found at $BACKEND_DIR${NC}"
    echo -e "${YELLOW}Please run the main deploy.sh script first, or clone the repository:${NC}"
    echo -e "${YELLOW}  git clone https://github.com/aspiredigitx-web/fusion-saas.git $REPO_DIR${NC}"
    exit 1
fi

cd $BACKEND_DIR
echo -e "${GREEN}✓ In directory: $(pwd)${NC}"
echo ""

# Step 2: Make scripts executable
echo -e "${BLUE}🔧 Step 2: Making scripts executable...${NC}"
chmod +x deploy.sh setup-ssl.sh monitor.sh 2>/dev/null || true
echo -e "${GREEN}✓ Scripts are executable${NC}"
echo ""

# Step 3: Run main deployment script
echo -e "${BLUE}🚀 Step 3: Running main deployment script...${NC}"
echo -e "${YELLOW}This will take 5-10 minutes...${NC}"
echo ""

if [ -f "deploy.sh" ]; then
    ./deploy.sh
else
    echo -e "${RED}Error: deploy.sh not found${NC}"
    exit 1
fi

echo ""
echo -e "${GREEN}✅ Main deployment script completed!${NC}"
echo ""

# Step 4: Check .env file
echo -e "${BLUE}⚙️  Step 4: Checking environment configuration...${NC}"
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Creating .env file from env.sample...${NC}"
    cp env.sample .env
    echo -e "${GREEN}✓ .env file created${NC}"
else
    echo -e "${GREEN}✓ .env file exists${NC}"
fi

echo ""
echo -e "${YELLOW}⚠️  IMPORTANT: You need to edit .env file with your actual credentials${NC}"
echo -e "${YELLOW}Run this command to edit:${NC}"
echo -e "${BLUE}  sudo nano $BACKEND_DIR/.env${NC}"
echo ""
echo -e "${YELLOW}After editing .env, run:${NC}"
echo -e "${BLUE}  cd $BACKEND_DIR${NC}"
echo -e "${BLUE}  sudo docker-compose restart${NC}"
echo -e "${BLUE}  curl http://localhost:8000/api/health${NC}"
echo ""

# Step 5: Show current status
echo -e "${BLUE}📊 Step 5: Current deployment status...${NC}"
echo ""

# Check Docker containers
if command -v docker-compose &> /dev/null; then
    echo -e "${YELLOW}Docker containers:${NC}"
    docker-compose ps || echo "No containers running"
    echo ""
fi

# Check if service is responding
echo -e "${YELLOW}Health check:${NC}"
if curl -f -s http://localhost:8000/api/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Backend is responding!${NC}"
    curl -s http://localhost:8000/api/health | python3 -m json.tool 2>/dev/null || curl -s http://localhost:8000/api/health
else
    echo -e "${RED}✗ Backend is not responding yet${NC}"
    echo -e "${YELLOW}This is normal if you haven't configured .env yet${NC}"
    echo -e "${YELLOW}After configuring .env and restarting, it should work${NC}"
fi

echo ""
echo -e "${GREEN}═══════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}✅ Deployment script completed!${NC}"
echo -e "${GREEN}═══════════════════════════════════════════════════════════${NC}"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo -e "1. Edit .env file: ${BLUE}sudo nano $BACKEND_DIR/.env${NC}"
echo -e "2. Restart containers: ${BLUE}cd $BACKEND_DIR && sudo docker-compose restart${NC}"
echo -e "3. Verify health: ${BLUE}curl http://localhost:8000/api/health${NC}"
echo ""

