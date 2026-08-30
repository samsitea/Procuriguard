# Quick Run Guide - ProcuriGuard

## Prerequisites

1. **Python 3.9+** (Python 3.10+ recommended)
2. **Google Gemini API Key** - Get one from [Google AI Studio](https://makersuite.google.com/app/apikey)

## Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set up environment:**
```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your API key
# GOOGLE_API_KEY=your_actual_api_key_here
```

## Running the Application

### Option 1: Using the run script (Recommended)
```bash
python run.py
```

Or with custom port:
```bash
python run.py --port 8080 --host 127.0.0.1
```

### Option 2: Using ADK CLI
```bash
# Install the package first
pip install -e .

# Then run
adk run
```

### Option 3: Direct Flask execution
```bash
python -m web_frontend.flask_app
```

## Access the Application

Once running, open your browser and navigate to:
- **http://localhost:8080** (default)
- **http://127.0.0.1:8080**

## Usage

1. **Upload or paste RFP text** - The Request for Proposal document
2. **Upload or paste Vendor bid text** - The vendor's proposal
3. **Click "Analyze"** - The system will:
   - Extract mandatory clauses from the RFP
   - Analyze vendor compliance
   - Assess risks
   - Generate a compliance report

## Troubleshooting

### "GOOGLE_API_KEY not found" error
- Make sure you created a `.env` file in the project root
- Ensure it contains: `GOOGLE_API_KEY=your_key_here`
- No quotes around the key value

### Import errors
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.9+)

### Port already in use
- Use a different port: `python run.py --port 8081`
- Or stop the process using port 8080

### PDF/DOCX processing errors
- Ensure `pypdf` or `PyPDF2` is installed
- For DOCX files, ensure `python-docx` is installed

## Health Check

Run the health check script to verify everything is working:
```bash
python check_health.py --check-env
```

## Development

For development with auto-reload:
```bash
# Set FLASK_ENV=development in .env or export it
export FLASK_ENV=development
python run.py
```

