import json
from typing import List, Dict
import google.generativeai as genai
from google.ai.generativelanguage_v1beta.types import content
from app.config.settings import GOOGLE_API_KEY

class RiskAgent:
    def __init__(self):
        genai.configure(api_key=GOOGLE_API_KEY)
        # Define the schema for risk assessment output
        generation_config = {
            "response_mime_type": "application/json",
            "response_schema": content.Schema(
                type=content.Type.ARRAY,
                items=content.Schema(
                    type=content.Type.OBJECT,
                    properties={
                        "clause_id": content.Schema(type=content.Type.STRING),
                        "risk_level": content.Schema(
                            type=content.Type.STRING,
                            enum=["High", "Medium", "Low"]
                        ),
                        "reason": content.Schema(type=content.Type.STRING),
                        "potential_impact": content.Schema(type=content.Type.STRING),
                    },
                    required=["clause_id", "risk_level", "reason", "potential_impact"],
                ),
            ),
        }
        self.model = genai.GenerativeModel(
            model_name='gemini-3.6-flash',
            generation_config=generation_config
        )
    
    def assess_risks(self, compliance_results: List[Dict], clauses: List[Dict]) -> List[Dict]:
        compliance_json = json.dumps(compliance_results, indent=2)
        clauses_json = json.dumps(clauses, indent=2)
        
        prompt = f"""Evaluate these compliance results and assign risk levels (High, Medium, Low).

        CRITICAL: ETHICAL AND LEGAL VIOLATIONS MUST OUTWEIGH TECHNICAL STRENGTHS
        If a vendor has strong technical capabilities but violates ethical or legal requirements, 
        the risk level must reflect the ethical/legal violation, not the technical strength.

        HIGH RISK CRITERIA - Assign HIGH RISK if ANY of the following apply:
        
        1. DATA RESIDENCY VIOLATIONS:
           - Vendor cannot guarantee data residency requirements (e.g., data must stay in specific country/region)
           - Vendor's infrastructure is located in prohibited jurisdictions
           - Vendor cannot provide data sovereignty guarantees
           - Cross-border data transfers violate regulations (GDPR, CCPA, etc.)
           - Data storage locations are unclear or non-compliant
        
        2. AUDIT RESTRICTIONS:
           - Vendor restricts or limits audit access
           - Vendor requires advance notice for audits (beyond reasonable notice)
           - Vendor charges excessive fees for audit access
           - Vendor refuses to allow third-party audits
           - Vendor limits audit scope or duration
           - Vendor requires non-disclosure agreements that restrict audit findings
           - Vendor does not provide audit logs or documentation
        
        3. AI MODEL EXPLAINABILITY LACKING:
           - AI/ML models lack transparency or explainability
           - Vendor cannot explain how AI models make decisions
           - No documentation on AI model architecture or training data
           - Black box AI systems without interpretability features
           - No mechanism for understanding AI decision-making process
           - AI models used in critical decisions without explainability requirements met
        
        4. BIAS AUDITS MISSING:
           - No bias audit or fairness assessment conducted
           - Vendor cannot demonstrate bias testing or mitigation
           - AI models not tested for discriminatory outcomes
           - No ongoing monitoring for algorithmic bias
           - Vendor lacks diversity in training data or model validation
           - No documentation of bias assessment or fairness metrics
        
        5. ETHICAL AND LEGAL VIOLATIONS (HIGH PRIORITY):
           - Violations of data protection regulations (GDPR, CCPA, HIPAA, etc.)
           - Violations of anti-discrimination laws
           - Violations of human rights requirements
           - Violations of labor laws or fair employment practices
           - Violations of environmental regulations
           - Violations of anti-corruption or anti-bribery laws
           - Intellectual property violations
           - Contractual non-compliance with legal requirements
           - Violations of industry-specific regulations
        
        RISK LEVEL ASSIGNMENT RULES:
        
        HIGH RISK:
        - Any data residency violation
        - Any audit restriction
        - AI models lacking explainability
        - Missing bias audits
        - Any ethical violation (regardless of technical strength)
        - Any legal violation (regardless of technical strength)
        - Non-compliant with critical security requirements
        - Non-compliant with regulatory requirements (HIPAA, GDPR, SOC2, etc.)
        - Vendor explicitly states they cannot meet mandatory requirements
        
        MEDIUM RISK:
        - Partial compliance with important requirements
        - Vague commitments that may not be fulfilled
        - Technical capabilities present but implementation unclear
        - Conditional compliance (subject to certain conditions)
        - Compliance depends on third-party services without guarantees
        
        LOW RISK:
        - Full compliance with all requirements
        - Clear, specific commitments
        - Strong evidence of capability
        - No ethical or legal concerns
        - Minor gaps that can be easily addressed
        
        PRIORITIZATION RULES:
        1. Ethical violations ALWAYS result in HIGH RISK, regardless of technical capabilities
        2. Legal violations ALWAYS result in HIGH RISK, regardless of technical capabilities
        3. Data residency violations ALWAYS result in HIGH RISK
        4. Audit restrictions ALWAYS result in HIGH RISK
        5. AI explainability issues ALWAYS result in HIGH RISK
        6. Missing bias audits ALWAYS result in HIGH RISK
        7. Technical strengths do NOT mitigate ethical/legal/regulatory violations
        
        MANDATORY RULE - AUTOMATIC HIGH RISK:
        - If clause_type is "Legal" AND status is NOT "Compliant" → risk_level MUST be "High"
        - If clause_type is "Ethical" AND status is NOT "Compliant" → risk_level MUST be "High"
        This rule applies regardless of any other factors or technical capabilities.
        
        COMPLIANCE RESULTS:
        {compliance_json}
        
        EXTRACTED CLAUSES (for context):
        {clauses_json}
        
        For each compliance result, return:
        - clause_id: The ID of the clause
        - risk_level: High, Medium, or Low (based on the criteria above)
        - reason: Specific explanation of why this risk level was assigned, referencing the violation type
        - potential_impact: Description of the potential consequences if this risk materializes
        
        IMPORTANT: Be strict with HIGH RISK assignments. When ethical, legal, regulatory, data residency, audit, or AI governance requirements are violated, assign HIGH RISK regardless of other factors.
        """

        try:
            # 3. No more manual splitting or cleaning needed!
            response = self.model.generate_content(prompt)
            risks = json.loads(response.text)
            
            # Map for merging
            risk_map = {r["clause_id"]: r for r in risks}
            
            # Create clause type lookup
            clause_type_map = {c.get("clause_id"): c.get("type", "") for c in clauses}
            
            # Merge results and apply mandatory rule
            results = []
            for comp in compliance_results:
                clause_id = comp.get("clause_id")
                status = comp.get("status", "")
                clause_type = clause_type_map.get(clause_id, "")
                
                # Get risk assessment from AI
                risk_assessment = risk_map.get(clause_id, {
                    "risk_level": "Medium",
                    "reason": "Missing data",
                    "potential_impact": "Requires review"
                })
                
                # MANDATORY RULE: Legal or Ethical non-compliance = High Risk
                if clause_type in ["Legal", "Ethical"] and status != "Compliant":
                    risk_assessment["risk_level"] = "High"
                    if "Legal" in risk_assessment.get("reason", ""):
                        risk_assessment["reason"] = f"Legal clause non-compliance automatically assigned HIGH RISK. {risk_assessment.get('reason', '')}"
                    elif "Ethical" in risk_assessment.get("reason", ""):
                        risk_assessment["reason"] = f"Ethical clause non-compliance automatically assigned HIGH RISK. {risk_assessment.get('reason', '')}"
                    else:
                        risk_assessment["reason"] = f"{clause_type} clause non-compliance automatically assigned HIGH RISK. Original: {risk_assessment.get('reason', '')}"
                    risk_assessment["potential_impact"] = f"Non-compliance with {clause_type.lower()} requirements poses significant legal/ethical risk. {risk_assessment.get('potential_impact', '')}"
                
                results.append({**comp, **risk_assessment})
            
            return results

        except Exception as e:
            print(f"Risk assessment failed: {e}")
            return compliance_results                                                                                                                                                            
            