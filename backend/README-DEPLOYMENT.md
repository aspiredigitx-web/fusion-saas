# AWS Lightsail Deployment Guide

This guide walks you through deploying the Fusion SaaS backend to AWS Lightsail using Docker.

## Prerequisites

- AWS account with Lightsail access
- Domain name (optional, for HTTPS)
- GitHub repository access

## Step-by-Step Deployment

### 1. Create Lightsail Instance

1. Go to AWS Lightsail Console
2. Click "Create instance"
3. Choose:
   - **Platform**: Linux/Unix
   - **Blueprint**: Ubuntu 22.04 LTS
   - **Instance plan**: At least 1GB RAM ($5/month minimum)
4. Name your instance: `fusion-saas-backend`
5. Click "Create instance"

### 2. Connect to Instance

1. Click on your instance
2. Click "Connect using SSH" or use your SSH key
3. You'll be connected to the instance terminal

### 3. Run Deployment Script

Once connected to your Lightsail instance, run:

```bash
# Download and run deployment script
curl -o deploy.sh https://raw.githubusercontent.com/aspiredigitx-web/fusion-saas/main/backend/deploy.sh
chmod +x deploy.sh
sudo ./deploy.sh
```

Or manually:

```bash
# Clone repository
sudo git clone https://github.com/aspiredigitx-web/fusion-saas.git /opt/fusion-saas
cd /opt/fusion-saas/backend

# Run deployment
sudo chmod +x deploy.sh
sudo ./deploy.sh
```

### 4. Configure Environment Variables

```bash
cd /opt/fusion-saas/backend
sudo nano .env
```

Fill in all required variables from `env.sample`:
- `SUPABASE_URL` and `SUPABASE_KEY`
- `JWT_SECRET`
- `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, etc.
- `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER`
- All other API keys

Save and exit (Ctrl+X, Y, Enter)

### 5. Restart Services

```bash
cd /opt/fusion-saas/backend
sudo docker-compose restart
```

### 6. Setup Static IP

1. In Lightsail Console, go to "Networking" tab
2. Click "Create static IP"
3. Attach it to your instance
4. Note the IP address

### 7. Configure Firewall (Ports)

1. In Lightsail Console, go to "Networking" tab
2. Click "Add rule"
3. Add:
   - **Application**: Custom
   - **Protocol**: TCP
   - **Port**: 80
   - **Source**: Anywhere (0.0.0.0/0)
4. Add another rule for port 443 (HTTPS)
5. Add rule for port 8000 (if needed for direct access)

### 8. Setup HTTPS (Option A: Certbot - Recommended)

If you have a domain name:

```bash
# Point your domain A record to the static IP
# Then run:
cd /opt/fusion-saas/backend
sudo chmod +x setup-ssl.sh
sudo ./setup-ssl.sh your-domain.com
```

### 9. Setup HTTPS (Option B: Lightsail Load Balancer)

1. In Lightsail Console, go to "Networking" → "Load balancers"
2. Click "Create load balancer"
3. Configure:
   - **Name**: fusion-saas-lb
   - **Instance**: Select your instance
   - **Health check**: HTTP on port 8000, path `/api/health`
4. Add SSL certificate:
   - Click "Create certificate"
   - Enter your domain
   - Follow validation steps
5. Attach certificate to load balancer
6. Your HTTPS URL will be the load balancer DNS name

### 10. Verify Deployment

```bash
# Check container status
sudo docker-compose ps

# Check logs
sudo docker-compose logs -f

# Test health endpoint
curl http://localhost:8000/api/health
```

### 11. Get Your Backend URL

- **HTTP**: `http://YOUR_STATIC_IP:8000` or `http://YOUR_DOMAIN`
- **HTTPS**: `https://YOUR_DOMAIN` or `https://YOUR_LOAD_BALANCER_DNS`

Use this URL for your Twilio webhook: `https://YOUR_DOMAIN/api/twilio/incoming`

## Monitoring & Logs

### View Logs

```bash
cd /opt/fusion-saas/backend
sudo docker-compose logs -f backend
```

### Restart Services

```bash
cd /opt/fusion-saas/backend
sudo docker-compose restart
```

### Update Deployment

```bash
cd /opt/fusion-saas
sudo git pull origin main
cd backend
sudo docker-compose build
sudo docker-compose up -d
```

## Troubleshooting

### Container won't start
```bash
sudo docker-compose logs backend
```

### Port already in use
```bash
sudo netstat -tulpn | grep 8000
sudo kill -9 <PID>
```

### Health check fails
```bash
curl http://localhost:8000/api/health
sudo docker-compose ps
```

## Security Notes

- Keep your `.env` file secure (never commit it)
- Regularly update system packages: `sudo apt update && sudo apt upgrade`
- Monitor logs for suspicious activity
- Use strong JWT secrets
- Enable firewall rules in Lightsail

## Support

For issues, check:
- Docker logs: `sudo docker-compose logs`
- Nginx logs: `sudo tail -f /var/log/nginx/error.log`
- System logs: `sudo journalctl -u docker`

