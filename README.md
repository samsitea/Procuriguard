# ProcuriGuard - AI-Powered Compliance Auditor

**ProcuriGuard** is an AI-powered, multi-agent compliance auditor that reads RFPs and vendor bids, checks every mandatory clause automatically, flags risks, and produces an auditable compliance report in minutes instead of weeks.

## 🎯 Core Features

- **Multi-Agent Architecture**: Three specialized AI agents working in pipeline
- **Automated Clause Extraction**: Identifies mandatory legal, technical, and ethical requirements
- **Evidence-Based Analysis**: Every decision backed by document quotes
- **Risk Assessment**: High/Medium/Low risk scoring with impact analysis
- **Auditable Reports**: Complete compliance scorecard with traceable decisions

## 🏗️ System Architecture

```
RFP + Vendor Bids
        ↓
Document Parsing & Indexing
        ↓
Clause Extraction (Agent 1: Compliance Agent)
        ↓
Bid Analysis (Agent 2: Reasoning Agent)
        ↓
Risk Assessment (Agent 3: Risk Agent)
        ↓
Final Auditable Report
```

## 🤖 Agents

### Agent 1: Compliance Agent
- **Role**: Perception + Extraction
- **Function**: Extracts mandatory clauses from RFP documents
- **Output**: Structured clause list with IDs, types, and requirements

### Agent 2: Reasoning Agent
- **Role**: Planning + Logical Comparison
- **Function**: Compares vendor bids against clauses with evidence
- **Output**: Compliance status (Compliant/Non-Compliant/Partial) with quotes

### Agent 3: Risk Agent
- **Role**: Reflection + Critique
- **Function**: Evaluates risk levels and potential impact
- **Output**: Risk assessment (High/Medium/Low) with impact analysis

## 🚀 Quick Start

### Prerequisites

- Python 3.9+ (Python 3.10+ recommended)
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

### Installation

1. **Navigate to backend directory:**
```bash
cd backend/app
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables:**
Create `backend/.env` file:
```env
GOOGLE_API_KEY=your_api_key_here
```

4. **Run the Streamlit app:**
```bash
streamlit run streamlit_app.py
```

Or use the provided scripts:
- **Windows:** `run_streamlit.bat`
- **Mac/Linux:** `./run_streamlit.sh`

The app will open in your browser at `http://localhost:8501`

### 🐳 Docker Quick Start

```bash
cd backend
docker build -t procuriguard .
docker run -p 8501:8501 --env-file .env procuriguard
```

**For detailed deployment instructions, see:**
- [Quick Start Guide](QUICK_START.md) - Get running in 5 minutes
- [Setup Guide](SETUP.md) - Detailed local setup
- [Deployment Guide](DEPLOYMENT.md) - Production deployment options

## 📖 Usage

1. **Upload RFP Document**: Upload the Request for Proposal (PDF/DOCX/TXT)
2. **Upload Vendor Bid**: Upload the vendor's proposal document
3. **Click "Analyze Compliance"**: The system will:
   - Extract mandatory clauses
   - Analyze vendor compliance
   - Assess risks
   - Generate report

4. **Review Results**:
   - Compliance scorecard
   - Detailed clause-by-clause analysis
   - Risk assessment
   - Downloadable audit report

## 📊 Output Format

### Compliance Scorecard
- Overall compliance percentage
- Risk breakdown (High/Medium/Low)
- Recommendation (Accept/Reject/Accept with Conditions)

### Detailed Analysis
For each clause:
- Requirement text
- Vendor response
- Compliance status
- Evidence (quoted from documents)
- Risk level and impact

### Audit Trail
- Every decision traceable
- Quote → Clause → Risk → Score
- Fully auditable report

## 🛠️ Technology Stack

- **LLM**: Google Gemini 2.0 Flash
- **Framework**: LangChain
- **UI**: Streamlit
- **Document Processing**: PyPDF2, python-docx
- **Vector DB**: ChromaDB (for future semantic search)

## 📁 Project Structure

```
app/
├── agents/
│   ├── compliance_agent.py    # Agent 1: Clause extraction
│   ├── reasoning_agent.py      # Agent 2: Compliance matching
│   └── risk_agent.py          # Agent 3: Risk assessment
├── services/
│   ├── document_processor.py  # PDF/DOCX parsing
│   └── compliance_orchestrator.py  # Pipeline coordinator
├── schemas/
│   └── compliance_schema.py   # Data models
├── config/
│   └── settings.py            # Configuration
├── streamlit_app.py           # Main UI
└── requirements.txt           # Dependencies
```

## 🎯 MVP Features (Phase 1)

✅ Upload RFP + 1 vendor bid  
✅ Extract 10-20 mandatory clauses  
✅ Generate compliance scorecard  
✅ Simple Streamlit UI  
✅ Downloadable audit report  

## 🔮 Future Enhancements

- Multi-vendor comparison (Phase 2)
- Human-in-the-loop approvals
- Explainability dashboard
- Government compliance templates
- Advanced semantic clause matching with RAG

## 📝 License

MIT License

## 🤝 Contributing

This is a hackathon/resume project. Contributions welcome!

---

**Built with ❤️ for transparent and efficient public procurement**

# Procuriguard
