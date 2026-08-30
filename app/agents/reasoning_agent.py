import json
from typing import List, Dict
import google.generativeai as genai
from google.ai.generativelanguage_v1beta.types import content
from app.config.settings import GOOGLE_API_KEY

class ReasoningAgent:
    """Performs clause-by-clause compliance matching using structured output."""
    
    def __init__(self):
        genai.configure(api_key=GOOGLE_API_KEY)
        # Define schema for structured compliance analysis output
        generation_config = {
            "response_mime_type": "application/json",
            "response_schema": content.Schema(
                type=content.Type.ARRAY,
                items=content.Schema(
                    type=content.Type.OBJECT,
                    properties={
                        "clause_id": content.Schema(type=content.Type.STRING),
                        "vendor_response": content.Schema(type=content.Type.STRING),
                        "status": content.Schema(
                            type=content.Type.STRING,
                            enum=["Compliant", "Non-Compliant", "Partial"]
                        ),
                        "evidence": content.Schema(type=content.Type.STRING),
                        "confidence": content.Schema(
                            type=content.Type.STRING,
                            enum=["High", "Medium", "Low"]
                        ),
                    },
                    required=["clause_id", "vendor_response", "status", "evidence", "confidence"],
                ),
            ),
        }
        self.model = genai.GenerativeModel(
            model_name='gemini-3.6-flash',
            generation_config=generation_config
        )
    
    def analyze_compliance(self, clauses: List[Dict], vendor_text: str) -> List[Dict]:
        clauses_json = json.dumps(clauses, indent=2)
        
        # System instruction helps the model understand its role better
        prompt = f"""
        Analyze the vendor proposal against the mandatory requirements provided.
        For every clause in the EXTRACTED CLAUSES, determine if the VENDOR PROPOSAL complies.
        
        CRITICAL: VAGUE PHRASE DETECTION
        If the vendor uses vague or non-committal phrases, treat the clause as PARTIAL or NON-COMPLIANT.
        
        VAGUE PHRASES TO FLAG (treat as PARTIAL or NON-COMPLIANT):
        - "aim to", "aims to", "aiming to"
        - "best effort", "best efforts", "reasonable best effort"
        - "industry standard", "standard industry practice", "typical industry standards"
        - "upon request", "as requested", "when requested", "if requested"
        - "will try", "will attempt", "will endeavor", "will seek to"
        - "may", "might", "could", "should" (when used instead of "must" or "shall")
        - "as appropriate", "as needed", "as required" (without specific commitment)
        - "generally", "typically", "usually", "normally" (indicating exceptions)
        - "to the extent possible", "where feasible", "where applicable"
        - "subject to", "depending on", "contingent upon"
        - "reasonable", "reasonable efforts" (without specific definition)
        - "similar", "equivalent", "comparable" (without clear specification)
        - "flexible", "adaptable", "customizable" (when specific requirements exist)
        - "we believe", "we think", "we expect" (opinion-based rather than commitment)
        - "can be provided", "available upon request", "can be arranged"
        
        COMPLIANCE ASSESSMENT RULES:
        1. COMPLIANT: Vendor explicitly states they meet the requirement with clear, specific language.
           - Uses definitive language: "we will", "we shall", "we guarantee", "we commit"
           - Provides specific details, numbers, or measurable commitments
           - No vague qualifiers or conditional language
        
        2. PARTIAL: Vendor addresses the requirement but uses vague language or non-committal phrases.
           - Uses any of the vague phrases listed above
           - Provides general statements without specific commitments
           - Mentions capability but doesn't guarantee compliance
           - Uses conditional language ("if", "when", "subject to")
           - States intent without clear commitment
        
        3. NON-COMPLIANT: Vendor does not address the requirement or explicitly states they cannot meet it.
           - Requirement is not mentioned at all
           - Vendor explicitly states they cannot comply
           - Vendor's response contradicts the requirement
           - Vendor provides an alternative that doesn't meet the requirement
        
        EVIDENCE REQUIREMENTS:
        - For COMPLIANT: Quote the specific text that demonstrates clear compliance
        - For PARTIAL: Quote the vague phrase(s) and explain why it's insufficient
        - For NON-COMPLIANT: Explain what's missing or why it doesn't comply
        
        CONFIDENCE LEVELS:
        - "High": Clear evidence of compliance/non-compliance with specific quotes
        - "Medium": Some evidence but may require clarification
        - "Low": Ambiguous response, needs manual review
        
        EXTRACTED CLAUSES:
        {clauses_json}

        VENDOR PROPOSAL:
        {vendor_text[:15000]}

        Return a JSON array of objects with these keys: 
        'clause_id', 'vendor_response', 'status' (Compliant/Non-Compliant/Partial), 'evidence', 'confidence'.
        
        IMPORTANT: Be strict about vague language. When in doubt between Compliant and Partial due to vague phrasing, choose Partial.
        """

        try:
            response = self.model.generate_content(prompt)
            # No need for manual string slicing/splitting
            return json.loads(response.text)
            
        except Exception as e:
            print(f"Error in reasoning analysis: {e}")
            # Reliable fallback logic
            return [{
                "clause_id": clause.get("clause_id", "UNKNOWN"),
                "vendor_response": "Manual review required",
                "status": "Partial",
                "evidence": f"Analysis failed: {str(e)}",
                "confidence": "Low"
            } for clause in clauses]