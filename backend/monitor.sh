#!/bin/bash

# Monitoring script for backend health and logs

set -e

REPO_DIR="/opt/fusion-saas/backend"

echo "📊 Fusion SaaS Backend Monitoring"
echo "=================================="
echo ""

# Check Docker status
echo "🐳 Docker Status:"
if command -v docker &> /dev/null; then
    docker ps --filter "name=fusion-saas-backend" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
else
    echo "Docker not installed"
fi

echo ""

# Check health endpoint
echo "🏥 Health Check:"
if curl -f -s http://localhost:8000/api/health > /dev/null 2>&1; then
    echo "✅ Backend is healthy"
    curl -s http://localhost:8000/api/health | jq .
else
    echo "❌ Backend health check failed"
fi

echo ""

# Check container logs (last 20 lines)
echo "📋 Recent Logs (last 20 lines):"
if [ -d "$REPO_DIR" ]; then
    cd $REPO_DIR
    docker-compose logs --tail=20 backend
else
    echo "Backend directory not found"
fi

echo ""

# System resources
echo "💻 System Resources:"
echo "CPU Usage:"
top -bn1 | grep "Cpu(s)" | sed "s/.*, *\([0-9.]*\)%* id.*/\1/" | awk '{print 100 - $1"%"}'
echo ""
echo "Memory Usage:"
free -h
echo ""
echo "Disk Usage:"
df -h /

echo ""
echo "🌐 Network Status:"
netstat -tulpn | grep -E ":(80|443|8000)" || echo "No services listening on ports 80, 443, or 8000"

