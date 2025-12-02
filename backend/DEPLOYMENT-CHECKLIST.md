# Deployment Checklist

## Pre-Deployment
- [ ] AWS Lightsail instance created (Ubuntu 22.04 LTS)
- [ ] Static IP created and attached (optional, but recommended)
- [ ] Firewall rules configured (ports 80, 443, 8000)
- [ ] SSH access to instance verified
- [ ] Domain DNS pointing to static IP (if using domain)

## During Deployment

### Step 1: Connect to Instance
```bash
# Via Lightsail Console or SSH
ssh ubuntu@YOUR_INSTANCE_IP
```

### Step 2: Run Deployment Script
```bash
cd /opt/fusion-saas/backend
sudo chmod +x deploy.sh setup-ssl.sh monitor.sh
sudo ./deploy.sh
```

**Expected Output:**
- ✅ System packages updated
- ✅ Docker installed
- ✅ Docker Compose installed
- ✅ Certbot installed
- ✅ Nginx installed
- ✅ Repository cloned
- ✅ .env file created (if not exists)
- ✅ Docker image built
- ✅ Containers started
- ✅ Health check passed
- ✅ Nginx configured

**If errors occur:**
- Check logs: `sudo docker-compose logs`
- Verify .env file exists
- Check port 8000 is not in use: `sudo netstat -tulpn | grep 8000`

### Step 3: Configure Environment Variables
```bash
cd /opt/fusion-saas/backend
sudo nano .env
```

**Required Variables:**
- `SUPABASE_URL` - Your Supabase project URL
- `SUPABASE_KEY` - Your Supabase anon key
- `JWT_SECRET` - Strong random secret (generate with: `openssl rand -hex 32`)
- `OPENAI_API_KEY` - OpenAI API key
- `ANTHROPIC_API_KEY` - Anthropic API key
- `TWILIO_ACCOUNT_SID` - Twilio account SID
- `TWILIO_AUTH_TOKEN` - Twilio auth token
- `TWILIO_PHONE_NUMBER` - Your Twilio phone number
- Other API keys as needed

### Step 4: Restart Services
```bash
cd /opt/fusion-saas/backend
sudo docker-compose restart
```

### Step 5: Verify Health Endpoint
```bash
# From server
curl http://localhost:8000/api/health

# Expected response:
# {"status":"ok","message":"Backend running"}

# From your local machine
curl http://YOUR_STATIC_IP:8000/api/health
```

## Post-Deployment

### SSL Setup (If using domain)
```bash
cd /opt/fusion-saas/backend
sudo ./setup-ssl.sh your-domain.com
```

### Verify All Endpoints
```bash
# Health
curl https://YOUR_DOMAIN/api/health

# Root
curl https://YOUR_DOMAIN/

# Docs
# Visit: https://YOUR_DOMAIN/docs
```

### Monitoring
```bash
cd /opt/fusion-saas/backend
sudo ./monitor.sh
```

## Troubleshooting

### Container won't start
```bash
sudo docker-compose logs backend
sudo docker-compose ps
```

### Port already in use
```bash
sudo lsof -i :8000
sudo kill -9 <PID>
sudo docker-compose restart
```

### Health check fails
```bash
# Check if container is running
sudo docker ps

# Check logs
sudo docker-compose logs backend

# Test manually
sudo docker exec -it fusion-saas-backend curl http://localhost:8000/api/health
```

### Nginx not working
```bash
# Check Nginx status
sudo systemctl status nginx

# Check Nginx config
sudo nginx -t

# View Nginx logs
sudo tail -f /var/log/nginx/error.log
```

### Environment variables not loading
```bash
# Verify .env file exists and has correct format
cat .env

# Check if variables are being read
sudo docker-compose config
```

## Final Verification

- [ ] Health endpoint responds: `/api/health`
- [ ] All API routes accessible
- [ ] HTTPS working (if domain configured)
- [ ] Nginx reverse proxy working
- [ ] Docker containers running
- [ ] Logs accessible
- [ ] Environment variables loaded
- [ ] Twilio webhook URL ready: `https://YOUR_DOMAIN/api/twilio/incoming`

## Your Backend URLs

- **HTTP**: `http://YOUR_STATIC_IP:8000` or `http://YOUR_DOMAIN`
- **HTTPS**: `https://YOUR_DOMAIN`
- **API Docs**: `https://YOUR_DOMAIN/docs`
- **Twilio Webhook**: `https://YOUR_DOMAIN/api/twilio/incoming`

## Next Steps

1. ✅ Backend deployed and verified
2. 🔗 Update Twilio webhook URL in Twilio Console
3. 🧪 Test all API endpoints
4. 📊 Monitor logs and performance
5. 🔒 Review security settings

