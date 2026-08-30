# ProcuriGuard - Deployment Guide

Complete guide for running and deploying ProcuriGuard in various environments.

---

## 📋 Table of Contents

1. [Local Development](#local-development)
2. [Docker Deployment](#docker-deployment)
3. [Cloud Deployment](#cloud-deployment)
4. [Production Considerations](#production-considerations)
5. [Troubleshooting](#troubleshooting)

---

## 🖥️ Local Development

### Prerequisites

- **Python 3.9+** (Python 3.10+ recommended)
- **pip** (Python package manager)
- **Google Gemini API Key** ([Get one here](https://makersuite.google.com/app/apikey))

### Step-by-Step Setup

#### 1. Clone/Navigate to Project

```bash
cd backend
```

#### 2. Create Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies

```bash
cd app
pip install -r requirements.txt
```

#### 4. Configure Environment Variables

Create a `.env` file in the `backend` directory (not `backend/app`):

**Windows:**
```bash
cd ..
echo GOOGLE_API_KEY=your_api_key_here > .env
```

**Mac/Linux:**
```bash
cd ..
echo "GOOGLE_API_KEY=your_api_key_here" > .env
```

Or manually create `backend/.env`:
```env
GOOGLE_API_KEY=your_actual_google_api_key_here
```

#### 5. Run the Application

**Option A: Using provided scripts**

**Windows:**
```bash
run_streamlit.bat
```

**Mac/Linux:**
```bash
chmod +x run_streamlit.sh
./run_streamlit.sh
```

**Option B: Direct command**
```bash
cd app
streamlit run streamlit_app.py
```

**Option C: With custom port**
```bash
cd app
streamlit run streamlit_app.py --server.port 8501
```

#### 6. Access the Application

Open your browser and navigate to:
```
http://localhost:8501
```

---

## 🐳 Docker Deployment

### Prerequisites

- **Docker** installed ([Get Docker](https://www.docker.com/get-started))
- **Docker Compose** (optional, for easier management)

### Option 1: Dockerfile Deployment

#### 1. Create Dockerfile

Create `backend/Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY app/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ .

# Expose Streamlit port
EXPOSE 8501

# Health check
HEALTHCHECK CMD python -c "import requests; requests.get('http://localhost:8501/_stcore/health')"

# Run Streamlit
CMD ["streamlit", "run", "streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

#### 2. Build Docker Image

```bash
cd backend
docker build -t procuriguard:latest .
```

#### 3. Run Container

**With environment variable:**
```bash
docker run -d \
  -p 8501:8501 \
  -e GOOGLE_API_KEY=your_api_key_here \
  --name procuriguard \
  procuriguard:latest
```

**With .env file:**
```bash
docker run -d \
  -p 8501:8501 \
  --env-file .env \
  --name procuriguard \
  procuriguard:latest
```

#### 4. Access Application

```
http://localhost:8501
```

#### 5. View Logs

```bash
docker logs procuriguard
```

#### 6. Stop Container

```bash
docker stop procuriguard
docker rm procuriguard
```

### Option 2: Docker Compose (Recommended)

#### 1. Create docker-compose.yml

Create `backend/docker-compose.yml`:

```yaml
version: '3.8'

services:
  procuriguard:
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "8501:8501"
    environment:
      - GOOGLE_API_KEY=${GOOGLE_API_KEY}
    env_file:
      - .env
    volumes:
      - ./app:/app
      - ./data:/app/data
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "python", "-c", "import requests; requests.get('http://localhost:8501/_stcore/health')"]
      interval: 30s
      timeout: 10s
      retries: 3
```

#### 2. Run with Docker Compose

```bash
docker-compose up -d
```

#### 3. View Logs

```bash
docker-compose logs -f
```

#### 4. Stop Services

```bash
docker-compose down
```

---

## ☁️ Cloud Deployment

### Option 1: Streamlit Cloud (Easiest)

#### 1. Prepare Repository

1. Push your code to GitHub
2. Ensure `.env` is in `.gitignore` (never commit API keys!)

#### 2. Deploy to Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click "New app"
4. Select your repository
5. Set:
   - **Main file path**: `app/streamlit_app.py`
   - **Python version**: 3.10
6. Add secrets:
   - Go to "Advanced settings" → "Secrets"
   - Add:
     ```toml
     GOOGLE_API_KEY = "your_api_key_here"
     ```
7. Click "Deploy"

#### 3. Access Your App

Your app will be available at:
```
https://your-app-name.streamlit.app
```

### Option 2: Google Cloud Run

#### 1. Install Google Cloud SDK

```bash
# Download from: https://cloud.google.com/sdk/docs/install
```

#### 2. Build and Push Container

```bash
# Set project
gcloud config set project YOUR_PROJECT_ID

# Build container
docker build -t gcr.io/YOUR_PROJECT_ID/procuriguard:latest .

# Push to Container Registry
docker push gcr.io/YOUR_PROJECT_ID/procuriguard:latest
```

#### 3. Deploy to Cloud Run

```bash
gcloud run deploy procuriguard \
  --image gcr.io/YOUR_PROJECT_ID/procuriguard:latest \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_API_KEY=your_api_key_here \
  --port 8501 \
  --memory 2Gi \
  --cpu 2
```

#### 4. Access Your App

Cloud Run will provide a URL like:
```
https://procuriguard-xxxxx.run.app
```

### Option 3: AWS EC2 / Lightsail

#### 1. Launch Instance

1. Launch EC2/Lightsail instance (Ubuntu 22.04 LTS)
2. SSH into instance

#### 2. Install Dependencies

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python
sudo apt install python3 python3-pip python3-venv -y

# Clone your repository
git clone YOUR_REPO_URL
cd backend
```

#### 3. Set Up Application

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
cd app
pip install -r requirements.txt

# Create .env file
cd ..
echo "GOOGLE_API_KEY=your_api_key" > .env
```

#### 4. Run with systemd (Production)

Create `/etc/systemd/system/procuriguard.service`:

```ini
[Unit]
Description=ProcuriGuard Streamlit App
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/backend/app
Environment="PATH=/home/ubuntu/backend/venv/bin"
Environment="GOOGLE_API_KEY=your_api_key"
ExecStart=/home/ubuntu/backend/venv/bin/streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable procuriguard
sudo systemctl start procuriguard
sudo systemctl status procuriguard
```

#### 5. Set Up Nginx Reverse Proxy (Optional)

Install Nginx:
```bash
sudo apt install nginx -y
```

Create `/etc/nginx/sites-available/procuriguard`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable and restart:
```bash
sudo ln -s /etc/nginx/sites-available/procuriguard /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Option 4: Azure App Service

#### 1. Create App Service

```bash
# Install Azure CLI
# Login: az login

# Create resource group
az group create --name procuriguard-rg --location eastus

# Create App Service plan
az appservice plan create \
  --name procuriguard-plan \
  --resource-group procuriguard-rg \
  --sku B1 \
  --is-linux

# Create web app
az webapp create \
  --resource-group procuriguard-rg \
  --plan procuriguard-plan \
  --name procuriguard-app \
  --runtime "PYTHON:3.10"
```

#### 2. Configure Environment Variables

```bash
az webapp config appsettings set \
  --resource-group procuriguard-rg \
  --name procuriguard-app \
  --settings GOOGLE_API_KEY=your_api_key_here
```

#### 3. Deploy Code

```bash
# Install Azure CLI extension
az extension add --name webapp

# Deploy from local directory
az webapp up \
  --resource-group procuriguard-rg \
  --name procuriguard-app \
  --runtime "PYTHON:3.10"
```

---

## 🚀 Production Considerations

### Security

1. **Never commit API keys**
   - Add `.env` to `.gitignore`
   - Use environment variables or secrets management

2. **Use HTTPS**
   - Set up SSL certificates (Let's Encrypt)
   - Configure reverse proxy (Nginx/Traefik)

3. **Rate Limiting**
   - Implement rate limiting for API calls
   - Consider adding authentication

4. **Input Validation**
   - Validate file uploads
   - Limit file sizes
   - Sanitize inputs

### Performance

1. **Caching**
   - Cache document parsing results
   - Use Redis for session storage

2. **Scaling**
   - Use load balancer for multiple instances
   - Consider async processing for large documents

3. **Monitoring**
   - Set up logging (e.g., CloudWatch, Datadog)
   - Monitor API usage and costs
   - Track error rates

### Environment Variables

Create `.env.production`:

```env
GOOGLE_API_KEY=your_production_api_key
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=0.0.0.0
STREAMLIT_SERVER_HEADLESS=true
STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
```

---

## 🔧 Troubleshooting

### Common Issues

#### 1. "GOOGLE_API_KEY not found"

**Solution:**
- Verify `.env` file exists in `backend/` directory
- Check file contains: `GOOGLE_API_KEY=your_key`
- Restart the application

#### 2. "Module not found" errors

**Solution:**
```bash
pip install -r app/requirements.txt
```

#### 3. Port already in use

**Solution:**
```bash
# Find process using port 8501
# Windows:
netstat -ano | findstr :8501

# Mac/Linux:
lsof -i :8501

# Kill process or use different port
streamlit run streamlit_app.py --server.port 8502
```

#### 4. Docker build fails

**Solution:**
- Check Dockerfile syntax
- Verify all dependencies in requirements.txt
- Check Docker logs: `docker logs procuriguard`

#### 5. Slow document processing

**Solution:**
- Increase timeout settings
- Process documents in chunks
- Consider async processing

### Debug Mode

Run with debug logging:

```bash
streamlit run streamlit_app.py --logger.level=debug
```

### Check Logs

**Docker:**
```bash
docker logs procuriguard -f
```

**Systemd:**
```bash
sudo journalctl -u procuriguard -f
```

---

## 📊 Monitoring & Health Checks

### Health Check Endpoint

Streamlit provides health check at:
```
http://localhost:8501/_stcore/health
```

### Monitoring Script

Create `backend/check_health.py`:

```python
import requests
import sys

try:
    response = requests.get("http://localhost:8501/_stcore/health", timeout=5)
    if response.status_code == 200:
        print("✅ ProcuriGuard is healthy")
        sys.exit(0)
    else:
        print(f"❌ Health check failed: {response.status_code}")
        sys.exit(1)
except Exception as e:
    print(f"❌ Health check error: {e}")
    sys.exit(1)
```

---

## 📝 Quick Reference

### Local Development
```bash
cd backend/app
pip install -r requirements.txt
streamlit run streamlit_app.py
```

### Docker
```bash
docker build -t procuriguard .
docker run -p 8501:8501 -e GOOGLE_API_KEY=xxx procuriguard
```

### Docker Compose
```bash
docker-compose up -d
```

### Stop Application
```bash
# Local: Ctrl+C
# Docker: docker stop procuriguard
# Docker Compose: docker-compose down
```

---

## 🆘 Getting Help

- Check logs for error messages
- Verify environment variables
- Test with sample documents
- Review API key permissions
- Check network connectivity

---

**Happy Deploying! 🚀**

