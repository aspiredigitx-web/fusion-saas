#!/bin/bash

# AWS Lightsail Deployment Script for Fusion SaaS Backend
# This script automates the deployment process

set -e

echo "🚀 Starting Fusion SaaS Backend Deployment..."

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo -e "${RED}Please run as root or with sudo${NC}"
    exit 1
fi

# Update system
echo -e "${YELLOW}📦 Updating system packages...${NC}"
apt-get update && apt-get upgrade -y

# Install Docker
if ! command -v docker &> /dev/null; then
    echo -e "${YELLOW}🐳 Installing Docker...${NC}"
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    rm get-docker.sh
    systemctl enable docker
    systemctl start docker
else
    echo -e "${GREEN}✓ Docker already installed${NC}"
fi

# Install Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo -e "${YELLOW}🐳 Installing Docker Compose...${NC}"
    curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
else
    echo -e "${GREEN}✓ Docker Compose already installed${NC}"
fi

# Install Certbot for SSL
if ! command -v certbot &> /dev/null; then
    echo -e "${YELLOW}🔒 Installing Certbot...${NC}"
    apt-get install -y certbot python3-certbot-nginx
else
    echo -e "${GREEN}✓ Certbot already installed${NC}"
fi

# Install Nginx for reverse proxy
if ! command -v nginx &> /dev/null; then
    echo -e "${YELLOW}🌐 Installing Nginx...${NC}"
    apt-get install -y nginx
    systemctl enable nginx
    systemctl start nginx
else
    echo -e "${GREEN}✓ Nginx already installed${NC}"
fi

# Clone or update repository
REPO_DIR="/opt/fusion-saas"
if [ -d "$REPO_DIR" ]; then
    echo -e "${YELLOW}📥 Updating repository...${NC}"
    cd $REPO_DIR
    git pull origin main
else
    echo -e "${YELLOW}📥 Cloning repository...${NC}"
    mkdir -p $REPO_DIR
    git clone https://github.com/aspiredigitx-web/fusion-saas.git $REPO_DIR
fi

# Navigate to backend directory
cd $REPO_DIR/backend

# Check if .env exists, if not create from env.sample
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚙️  Creating .env file from env.sample...${NC}"
    cp env.sample .env
    echo -e "${RED}⚠️  Please edit .env file with your actual credentials!${NC}"
    echo -e "${YELLOW}Run: nano .env${NC}"
fi

# Build and start Docker containers
echo -e "${YELLOW}🔨 Building Docker image...${NC}"
docker-compose build

echo -e "${YELLOW}🚀 Starting containers...${NC}"
docker-compose up -d

# Wait for service to be ready
echo -e "${YELLOW}⏳ Waiting for service to start...${NC}"
sleep 10

# Check health endpoint
echo -e "${YELLOW}🏥 Checking health endpoint...${NC}"
for i in {1..30}; do
    if curl -f http://localhost:8000/api/health > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Backend is healthy!${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "${RED}✗ Backend health check failed${NC}"
        docker-compose logs
        exit 1
    fi
    sleep 2
done

# Setup Nginx reverse proxy
echo -e "${YELLOW}🌐 Configuring Nginx...${NC}"
cat > /etc/nginx/sites-available/fusion-saas <<EOF
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_cache_bypass \$http_upgrade;
    }
}
EOF

# Enable site
ln -sf /etc/nginx/sites-available/fusion-saas /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t && systemctl reload nginx

echo -e "${GREEN}✅ Deployment complete!${NC}"
echo -e "${YELLOW}📝 Next steps:${NC}"
echo -e "1. Edit .env file: nano $REPO_DIR/backend/.env"
echo -e "2. Restart containers: cd $REPO_DIR/backend && docker-compose restart"
echo -e "3. Setup SSL with Certbot: certbot --nginx -d your-domain.com"
echo -e "4. Your backend is running on: http://$(curl -s ifconfig.me):8000"

