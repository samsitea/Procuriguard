import json
from typing import List, Dict
import google.generativeai as genai
from google.ai.generativelanguage_v1beta.types import content

class ComplianceAgent:
    """Refined Agent for high-precision RFP compliance extraction."""
    
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        
        # Define the strict schema to ensure no 'hallucinated' fields
        generation_config = {
            "response_mime_type": "application/json",
            "response_schema": content.Schema(
                type=content.Type.ARRAY,
                items=content.Schema(
                    type=content.Type.OBJECT,
                    properties={
                        "clause_id": content.Schema(type=content.Type.STRING),
                        "type": content.Schema(type=content.Type.STRING, enum=["Legal", "Technical", "Regulatory", "Security"]),
                        "requirement": content.Schema(type=content.Type.STRING),
                        "mandatory_marker": content.Schema(type=content.Type.STRING), # The text that proves it's mandatory
                        "severity": content.Schema(type=content.Type.STRING, enum=["Critical", "Mandatory"]),
                    },
                    required=["clause_id", "type", "requirement", "mandatory_marker", "severity"],
                ),
            ),
        }
        
        self.model = genai.GenerativeModel(
            model_name='gemini-3.6-flash',
            generation_config=generation_config
        )

    def extract_clauses(self, rfp_text: str) -> List[Dict]:
        """
        Extracts ALL mandatory requirements with comprehensive coverage.
        """
        prompt = f"""
        ACT AS: A Senior Legal & Technical Compliance Auditor with expertise in procurement, data protection, and AI governance.
        TASK: Extract ALL mandatory requirements from the provided RFP document. Be thorough and comprehensive.
        
        CRITICAL INSTRUCTIONS - Extract ALL mandatory requirements:
        
        1. MANDATORY KEYWORDS - Pay special attention to these words and phrases:
           - "must", "must not", "must be"
           - "shall", "shall not", "shall be"
           - "strictly prohibited", "strictly required", "strictly enforced"
           - "required", "requirement", "requirements"
           - "mandatory", "mandatorily"
           - "will", "will not" (when used in imperative context)
           - "cannot", "may not" (when indicating prohibition)
           - "only", "exclusively" (when indicating restriction)
           - "prohibited", "forbidden", "not permitted"
           - "compliance is required", "must comply", "shall comply"
        
        2. CATEGORIZATION - Categorize requirements into:
           - LEGAL: 
             * Indemnity clauses, liability limitations, warranties
             * Intellectual property rights, licensing terms
             * Governing law, jurisdiction, dispute resolution
             * Contract terms, termination clauses
             * Ethical requirements, conflict of interest
             * Anti-corruption, anti-bribery provisions
             * Labor laws, employment requirements
           
           - TECHNICAL: 
             * System performance specifications, SLAs
             * Hardware/software requirements, compatibility
             * Integration requirements, API specifications
             * Scalability, availability, uptime requirements
             * Technical standards (ISO, IEEE, etc.)
           
           - REGULATORY: 
             * HIPAA, GDPR, CCPA, PIPEDA (data privacy regulations)
             * SOC2, ISO 27001, NIST (security frameworks)
             * FAR, DFARS (federal acquisition regulations)
             * Industry-specific regulations (FDA, SEC, etc.)
             * Export control, trade compliance
             * Environmental regulations
           
           - SECURITY: 
             * Encryption standards (AES-256, TLS 1.3, etc.)
             * Access controls, authentication requirements
             * Data residency, data sovereignty
             * Security certifications, penetration testing
             * Incident response, breach notification
             * Security audits, compliance audits
        
        3. DATA PROTECTION REQUIREMENTS - Extract ALL clauses related to:
           - Data privacy and protection standards
           - Personal data handling (PII, PHI, etc.)
           - Data retention and deletion policies
           - Data breach notification requirements
           - Right to access, rectification, erasure
           - Data processing agreements
           - Cross-border data transfer restrictions
           - Data anonymization and pseudonymization
           - Consent management requirements
        
        4. AI GOVERNANCE REQUIREMENTS - Extract ALL clauses related to:
           - AI/ML model transparency and explainability
           - Algorithmic bias and fairness requirements
           - AI ethics and responsible AI principles
           - AI model validation and testing
           - Human oversight and intervention requirements
           - AI risk assessment and mitigation
           - AI training data requirements and restrictions
           - AI audit trails and documentation
           - AI compliance with regulations (EU AI Act, etc.)
        
        5. ETHICAL REQUIREMENTS - Extract ALL clauses related to:
           - Ethical business practices
           - Corporate social responsibility
           - Environmental sustainability
           - Diversity and inclusion requirements
           - Fair labor practices
           - Human rights compliance
           - Supply chain ethics
        
        6. EXTRACTION RULES:
           - For 'clause_id', use the document's numbering (e.g., Section 4.2.1, Clause 3.5). If none exists, generate a sequential ID (CLAUSE-001, CLAUSE-002, etc.).
           - In 'mandatory_marker', quote the EXACT phrase or sentence that makes the requirement non-negotiable (include the keyword like "must", "shall", etc.).
           - Set 'severity' to "Critical" for requirements with "must", "shall", "strictly prohibited", or similar strong language.
           - Set 'severity' to "Mandatory" for requirements with "required", "mandatory", or similar language.
           - Extract requirements even if they appear in appendices, footnotes, or referenced documents.
           - Include requirements that are conditionally mandatory (e.g., "if X, then Y must...").
        
        7. COMPREHENSIVENESS:
           - Do NOT skip any mandatory requirements
           - Extract requirements from all sections of the document
           - Include both explicit and implicit mandatory requirements
           - Pay special attention to sections titled: "Requirements", "Compliance", "Standards", "Regulations", "Security", "Privacy", "Data Protection", "AI/ML", "Ethics"
        
        RFP DOCUMENT TEXT:
        {rfp_text[:10000]}
        
        IMPORTANT: Extract ALL mandatory requirements. Be thorough and comprehensive. Do not miss any requirements that contain mandatory keywords or relate to legal, ethical, regulatory, data protection, or AI governance matters.
        """

        try:
            response = self.model.generate_content(prompt)
            return json.loads(response.text)
        except Exception as e:
            print(f"Extraction Error: {e}")
            return []

# Usage
# agent = ComplianceAgent(GOOGLE_API_KEY)
# clauses = agent.extract_clauses(your_rfp_text)
