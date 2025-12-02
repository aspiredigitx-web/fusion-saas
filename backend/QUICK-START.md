# Quick Start Deployment Guide

## Automated Deployment (Recommended)

### Step 1: Create Lightsail Instance

**Option A: Using AWS Console (Easiest)**
1. Go to [AWS Lightsail Console](https://lightsail.aws.amazon.com/)
2. Click "Create instance"
3. Select:
   - **Platform**: Linux/Unix
   - **Blueprint**: Ubuntu 22.04 LTS
   - **Instance plan**: $5/month (1GB RAM) or higher
4. Name: `fusion-saas-backend`
5. Click "Create instance"

**Option B: Using AWS CLI**
```bash
# If you have AWS CLI configured
chmod +x create-lightsail-instance.sh
./create-lightsail-instance.sh
```

### Step 2: Connect and Deploy

1. **Connect to your instance:**
   - In Lightsail Console, click your instance
   - Click "Connect using SSH" (browser-based)
   - OR use SSH: `ssh ubuntu@YOUR_INSTANCE_IP`

2. **Run deployment script:**
```bash
# Clone repository
sudo git clone https://github.com/aspiredigitx-web/fusion-saas.git /opt/fusion-saas
cd /opt/fusion-saas/backend

# Make scripts executable
sudo chmod +x deploy.sh setup-ssl.sh monitor.sh

# Run deployment
sudo ./deploy.sh
```

### Step 3: Configure Environment

```bash
cd /opt/fusion-saas/backend
sudo nano .env
```

Fill in all required variables (see `env.sample` for reference).

### Step 4: Restart Services

```bash
cd /opt/fusion-saas/backend
sudo docker-compose restart
```

### Step 5: Setup Static IP

1. In Lightsail Console → Networking tab
2. Click "Create static IP"
3. Attach to your instance
4. Note the IP address

### Step 6: Open Ports

1. In Lightsail Console → Networking tab
2. Add firewall rules:
   - Port 80 (HTTP)
   - Port 443 (HTTPS)
   - Port 8000 (Optional, for direct access)

### Step 7: Setup HTTPS

**If you have a domain:**
```bash
# Point your domain A record to the static IP
# Then run:
cd /opt/fusion-saas/backend
sudo ./setup-ssl.sh your-domain.com
```

**If you don't have a domain:**
- Use the static IP: `http://YOUR_STATIC_IP:8000`
- Or use Lightsail Load Balancer with SSL certificate

### Step 8: Verify

```bash
# Check health
curl http://localhost:8000/api/health

# Or from your machine
curl http://YOUR_STATIC_IP:8000/api/health
```

### Step 9: Get Your Backend URL

- **HTTP**: `http://YOUR_STATIC_IP:8000` or `http://YOUR_DOMAIN`
- **HTTPS**: `https://YOUR_DOMAIN`

**For Twilio Webhook:**
```
https://YOUR_DOMAIN/api/twilio/incoming
```

## Monitoring

```bash
cd /opt/fusion-saas/backend
sudo ./monitor.sh
```

## Troubleshooting

### View logs
```bash
cd /opt/fusion-saas/backend
sudo docker-compose logs -f
```

### Restart services
```bash
sudo docker-compose restart
```

### Check status
```bash
sudo docker-compose ps
```

## Next Steps

1. ✅ Backend deployed
2. ✅ Health endpoint verified
3. ✅ HTTPS configured (if using domain)
4. 🔗 Update Twilio webhook URL
5. 🧪 Test all endpoints

