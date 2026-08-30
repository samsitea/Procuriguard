# ProcuriGuard - Quick Start Guide

Get ProcuriGuard running in 5 minutes! ⚡

## 🚀 Fastest Way to Run

### 1. Install Dependencies

```bash
cd backend/app
pip install -r requirements.txt
```

### 2. Set API Key

Create `backend/.env`:
```env
GOOGLE_API_KEY=your_google_api_key_here
```

Get your key: https://makersuite.google.com/app/apikey

### 3. Run

```bash
cd backend/app
streamlit run streamlit_app.py
```

### 4. Open Browser

Go to: http://localhost:8501

## 🐳 Docker Quick Start

### 1. Build & Run

```bash
cd backend
docker build -t procuriguard .
docker run -p 8501:8501 --env-file .env procuriguard
```

### 2. Or Use Docker Compose

```bash
cd backend
docker-compose up
```

## ✅ Verify It Works

1. Upload a sample RFP document (PDF/DOCX/TXT)
2. Upload a vendor bid document
3. Click "Analyze Compliance"
4. Review the results!

## 🆘 Problems?

- **API Key Error?** Check `.env` file is in `backend/` directory
- **Import Errors?** Run `pip install -r requirements.txt` again
- **Port Busy?** Use `--server.port 8502` flag

## 📚 More Info

- Full setup: See `SETUP.md`
- Deployment: See `DEPLOYMENT.md`
- Architecture: See `README.md`

---

**That's it! You're ready to audit compliance! ⚖️**

