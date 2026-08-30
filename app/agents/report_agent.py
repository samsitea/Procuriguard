"""
Agent 5: Executive Report Agent
Role: Synthesis + Communication
Turns raw clause-by-clause JSON into a narrative executive summary and a
concrete remediation / negotiation action plan. This is the agent that makes
the tool's output readable by a non-technical procurement executive.
"""

import json
from typing import List, Dict, Optional
import google.generativeai as genai
from google.ai.generativelanguage_v1beta.types import content
from app.config.settings import GOOGLE_API_KEY


class ReportAgent:
    """Generates an executive-ready narrative report and remediation plan."""

    def __init__(self):
        genai.configure(api_key=GOOGLE_API_KEY)

        generation_config = {
            "response_mime_type": "application/json",
            "response_schema": content.Schema(
                type=content.Type.OBJECT,
                properties={
                    "narrative_summary": content.Schema(type=content.Type.STRING),
                    "key_findings": content.Schema(
                        type=content.Type.ARRAY,
                        items=content.Schema(type=content.Type.STRING),
                    ),
                    "remediation_plan": content.Schema(
                        type=content.Type.ARRAY,
                        items=content.Schema(
                            type=content.Type.OBJECT,
                            properties={
                                "clause_id": content.Schema(type=content.Type.STRING),
                                "issue": content.Schema(type=content.Type.STRING),
                                "recommended_action": content.Schema(type=content.Type.STRING),
                                "priority": content.Schema(
                                    type=content.Type.STRING,
                                    enum=["Critical", "High", "Medium", "Low"],
                                ),
                            },
                            required=["clause_id", "issue", "recommended_action", "priority"],
                        ),
                    ),
                    "final_recommendation": content.Schema(type=content.Type.STRING),
                },
                required=["narrative_summary", "key_findings", "remediation_plan", "final_recommendation"],
            ),
        }

        self.model = genai.GenerativeModel(
            model_name='gemini-3.6-flash',
            generation_config=generation_config
        )

    def generate_report(
        self,
        summary: Dict,
        results: List[Dict],
        vendor_name: str = "Vendor",
        comparison: Optional[Dict] = None,
    ) -> Dict:
        """
        summary: output of orchestrator._generate_summary
        results: full per-clause compliance + risk results
        comparison: optional ComparisonAgent output, included when multiple vendors were analyzed
        """
        flagged = [r for r in results if r.get("status") != "Compliant"]

        prompt = f"""
        ACT AS: A compliance officer writing the executive summary section of a procurement
        audit report, for an audience of non-technical decision-makers (executives, not lawyers).

        TASK: Using the data below, write:
        1. narrative_summary: A 2-4 paragraph markdown-formatted executive summary. Plain
           language. Open with the bottom line (accept/reject/conditional), then explain why.
        2. key_findings: 3-6 short bullet-style strings, the most important takeaways.
        3. remediation_plan: For EACH non-compliant or partially-compliant clause below, give
           a concrete, actionable next step a procurement officer could actually send to the
           vendor (e.g. "Request written confirmation that data residency is limited to the EU
           before contract signature"). Prioritize Critical/High for legal, ethical, or
           high-risk items.
        4. final_recommendation: One decisive sentence.

        VENDOR: {vendor_name}

        SUMMARY SCORES:
        {json.dumps(summary, indent=2)}

        FLAGGED CLAUSES (non-compliant or partial):
        {json.dumps(flagged, indent=2)[:12000]}

        {"MULTI-VENDOR COMPARISON CONTEXT: " + json.dumps(comparison, indent=2)[:4000] if comparison else ""}
        """

        try:
            response = self.model.generate_content(prompt)
            return json.loads(response.text)
        except Exception as e:
            print(f"Report generation error: {e}")
            return {
                "narrative_summary": f"**Automated report generation failed.** Compliance score: "
                                      f"{summary.get('compliance_score', 'N/A')}%. Please review the "
                                      f"clause-by-clause table manually. (Error: {str(e)})",
                "key_findings": [f"{summary.get('non_compliant_count', 0)} non-compliant clauses found"],
                "remediation_plan": [
                    {
                        "clause_id": r.get("clause_id", "UNKNOWN"),
                        "issue": r.get("evidence", "See clause detail"),
                        "recommended_action": "Manual review required",
                        "priority": "Medium",
                    }
                    for r in flagged[:10]
                ],
                "final_recommendation": summary.get("recommendation", "Manual review recommended"),
            }