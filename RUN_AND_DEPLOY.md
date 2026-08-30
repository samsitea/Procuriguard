# ProcuriGuard - Run & Deploy Guide

Complete guide for running and deploying ProcuriGuard.

---

## 📖 Documentation Index

- **[QUICK_START.md](QUICK_START.md)** - Get running in 5 minutes ⚡
- **[SETUP.md](SETUP.md)** - Detailed local development setup
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Production deployment options
- **[README.md](README.md)** - Project overview and architecture

---

## 🚀 Quick Commands

### Local Development

```bash
# Install dependencies
cd backend/app
pip install -r requirements.txt

# Set up environment
cd ..
echo "GOOGLE_API_KEY=your_key" > .env

# Run application
cd app
streamlit run streamlit_app.py
```

### Docker

```bash
# Build and run
cd backend
docker build -t procuriguard .
docker run -p 8501:8501 --env-file .env procuriguard

# Or use Docker Compose
docker-compose up -d
```

### Health Check

```bash
python check_health.py
```

---

## 🎯 Deployment Options Summary

| Method | Best For | Difficulty | Cost |
|--------|----------|------------|------|
| **Local** | Development, Testing | ⭐ Easy | Free |
| **Docker** | Development, Testing | ⭐⭐ Medium | Free |
| **Streamlit Cloud** | Demos, Small Projects | ⭐ Easy | Free |
| **Google Cloud Run** | Production, Scalable | ⭐⭐⭐ Medium | Pay-per-use |
| **AWS EC2/Lightsail** | Production, Full Control | ⭐⭐⭐⭐ Hard | $5-20/month |
| **Azure App Service** | Production, Enterprise | ⭐⭐⭐ Medium | Pay-per-use |

---

## 📋 Prerequisites Checklist

- [ ] Python 3.9+ installed
- [ ] Google Gemini API key obtained
- [ ] `.env` file created with `GOOGLE_API_KEY`
- [ ] Dependencies installed (`pip install -r requirements.txt`)

---

## 🔗 Quick Links

- **Get API Key**: https://makersuite.google.com/app/apikey
- **Streamlit Cloud**: https://share.streamlit.io
- **Google Cloud**: https://cloud.google.com
- **Docker Hub**: https://hub.docker.com

---

## 🆘 Need Help?

1. Check [DEPLOYMENT.md](DEPLOYMENT.md) troubleshooting section
2. Run health check: `python check_health.py`
3. Check logs for error messages
4. Verify `.env` file configuration

---

**Choose your deployment method and follow the detailed guide! 🚀**

