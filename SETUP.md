# ProcuriGuard Setup Guide

## Quick Start (5 minutes)

### Step 1: Install Dependencies

```bash
cd backend/app
pip install -r requirements.txt
```

### Step 2: Get API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy the key

### Step 3: Configure Environment

Create a `.env` file in the `backend` directory:

```bash
# In backend directory (not backend/app)
echo GOOGLE_API_KEY=your_api_key_here > .env
```

Or manually create `backend/.env` with:
```
GOOGLE_API_KEY=your_actual_api_key_here
```

### Step 4: Run the App

**Windows:**
```bash
cd backend
run_streamlit.bat
```

**Mac/Linux:**
```bash
cd backend
chmod +x run_streamlit.sh
./run_streamlit.sh
```

**Or directly:**
```bash
cd backend/app
streamlit run streamlit_app.py
```

### Step 5: Test It

1. Open browser to `http://localhost:8501`
2. Upload a sample RFP document (PDF/DOCX/TXT)
3. Upload a sample vendor bid
4. Click "Analyze Compliance"
5. Review the results!

## Troubleshooting

### "GOOGLE_API_KEY not found"
- Make sure `.env` file is in `backend` directory (not `backend/app`)
- Check that the file contains: `GOOGLE_API_KEY=your_key`

### Import errors
- Make sure you're in the correct directory
- Run: `pip install -r requirements.txt` again

### Document parsing errors
- Ensure documents are valid PDF/DOCX files
- Try with simpler text files first

## Project Structure

```
backend/
├── .env                    # Your API keys (create this)
├── app/
│   ├── agents/            # Three AI agents
│   ├── services/          # Document processing & orchestration
│   ├── schemas/           # Data models
│   ├── config/            # Configuration
│   └── streamlit_app.py   # Main UI
└── requirements.txt        # Dependencies
```

## Next Steps

- Try with real RFP documents
- Customize the agents for your use case
- Add more document formats
- Integrate with your procurement system

