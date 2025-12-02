# Quick Deploy - Copy-Paste Commands

## Complete Deployment (All-in-One)

Copy and paste this entire block into your Lightsail terminal:

```bash
# Navigate to backend
cd /opt/fusion-saas/backend

# Make scripts executable
sudo chmod +x deploy.sh setup-ssl.sh monitor.sh

# Run deployment
sudo ./deploy.sh

# After deployment completes, configure environment
cd /opt/fusion-saas/backend
sudo nano .env
# (Fill in all variables, then Ctrl+X, Y, Enter to save)

# Restart services
sudo docker-compose restart

# Verify health
curl http://localhost:8000/api/health
```

## Step-by-Step (If you prefer)

### Step 1: Navigate and Prepare
```bash
cd /opt/fusion-saas/backend
sudo chmod +x deploy.sh setup-ssl.sh monitor.sh
```

### Step 2: Run Deployment
```bash
sudo ./deploy.sh
```

**Wait for completion** (5-10 minutes). You should see:
- ✅ Docker installed
- ✅ Repository cloned
- ✅ Docker image built
- ✅ Containers started
- ✅ Health check passed
- ✅ Nginx configured

### Step 3: Configure Environment
```bash
cd /opt/fusion-saas/backend
sudo nano .env
```

**Fill in these required variables:**
```
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
JWT_SECRET=your_jwt_secret_here
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_token
TWILIO_PHONE_NUMBER=your_twilio_number
```

**Save:** Ctrl+X, then Y, then Enter

### Step 4: Restart and Verify
```bash
sudo docker-compose restart
curl http://localhost:8000/api/health
```

**Expected output:**
```json
{"status":"ok","message":"Backend running"}
```

## Troubleshooting

### If deployment script fails:
```bash
# Check logs
cd /opt/fusion-saas/backend
sudo docker-compose logs

# Check container status
sudo docker-compose ps

# Restart manually
sudo docker-compose down
sudo docker-compose up -d
```

### If health check fails:
```bash
# Check if container is running
sudo docker ps

# View container logs
sudo docker-compose logs backend

# Check if port is available
sudo netstat -tulpn | grep 8000
```

### If .env file issues:
```bash
# Verify .env exists
ls -la /opt/fusion-saas/backend/.env

# Check format (no spaces around =)
cat /opt/fusion-saas/backend/.env
```

## Expected Final Output

After running `curl http://localhost:8000/api/health`, you should see:

```json
{
  "status": "ok",
  "message": "Backend running"
}
```

If you see this, your backend is successfully deployed! 🎉

