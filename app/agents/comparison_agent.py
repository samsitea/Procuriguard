"""
Agent 4: Vendor Comparison Agent
Role: Cross-Vendor Evaluation
Compares compliance + risk results across 2+ vendors bidding on the same RFP
and produces a ranked recommendation.
"""

import json
from typing import List, Dict
import google.generativeai as genai
from google.ai.generativelanguage_v1beta.types import content
from app.config.settings import GOOGLE_API_KEY


class ComparisonAgent:
    """Ranks multiple vendors against each other for the same RFP."""

    def __init__(self):
        genai.configure(api_key=GOOGLE_API_KEY)

        generation_config = {
            "response_mime_type": "application/json",
            "response_schema": content.Schema(
                type=content.Type.OBJECT,
                properties={
                    "rankings": content.Schema(
                        type=content.Type.ARRAY,
                        items=content.Schema(
                            type=content.Type.OBJECT,
                            properties={
                                "vendor_name": content.Schema(type=content.Type.STRING),
                                "rank": content.Schema(type=content.Type.INTEGER),
                                "strengths": content.Schema(
                                    type=content.Type.ARRAY,
                                    items=content.Schema(type=content.Type.STRING),
                                ),
                                "weaknesses": content.Schema(
                                    type=content.Type.ARRAY,
                                    items=content.Schema(type=content.Type.STRING),
                                ),
                                "verdict": content.Schema(
                                    type=content.Type.STRING,
                                    enum=["Recommended", "Acceptable with Conditions", "Not Recommended"],
                                ),
                            },
                            required=["vendor_name", "rank", "strengths", "weaknesses", "verdict"],
                        ),
                    ),
                    "recommended_vendor": content.Schema(type=content.Type.STRING),
                    "comparison_summary": content.Schema(type=content.Type.STRING),
                },
                required=["rankings", "recommended_vendor", "comparison_summary"],
            ),
        }

        self.model = genai.GenerativeModel(
            model_name='gemini-3.6-flash',
            generation_config=generation_config
        )

    def compare(self, vendor_summaries: Dict[str, Dict], vendor_results: Dict[str, List[Dict]]) -> Dict:
        """
        vendor_summaries: {vendor_name: summary_dict (from orchestrator._generate_summary)}
        vendor_results:   {vendor_name: [per-clause compliance+risk results]}
        """
        payload = {
            name: {
                "summary": vendor_summaries.get(name, {}),
                # Trim per-clause results to keep the prompt lean; only send what matters for judgment
                "flagged_clauses": [
                    {
                        "clause_id": r.get("clause_id"),
                        "status": r.get("status"),
                        "risk_level": r.get("risk_level"),
                        "reason": r.get("reason"),
                    }
                    for r in vendor_results.get(name, [])
                    if r.get("status") != "Compliant" or r.get("risk_level") == "High"
                ],
            }
            for name in vendor_summaries.keys()
        }

        prompt = f"""
        ACT AS: A senior procurement director making a final vendor selection decision.
        TASK: Compare the following vendors, who all bid on the SAME RFP, using their
        compliance scores, risk profiles, and flagged (non-compliant or high-risk) clauses.

        For each vendor, provide:
        - rank (1 = best) among the vendors provided
        - 2-4 concrete strengths (specific, not generic)
        - 2-4 concrete weaknesses / red flags (specific, reference the flagged clause reasons)
        - a verdict: "Recommended", "Acceptable with Conditions", or "Not Recommended"

        RULES:
        - A vendor with ANY high-risk legal/ethical non-compliance should generally rank below
          a vendor with only medium/low risk gaps, even if its raw compliance score is higher.
        - Be specific and evidence-based. Do not invent facts not present in the data.
        - recommended_vendor must be the vendor_name with rank 1.
        - comparison_summary: 3-5 sentences, plain language, suitable for a procurement executive.

        VENDOR DATA:
        {json.dumps(payload, indent=2)}
        """

        try:
            response = self.model.generate_content(prompt)
            return json.loads(response.text)
        except Exception as e:
            print(f"Comparison Error: {e}")
            # Fallback: rank purely by compliance_score - high_risk_count, no AI narrative
            fallback_rankings = sorted(
                vendor_summaries.items(),
                key=lambda kv: (-kv[1].get("compliance_score", 0), kv[1].get("high_risk_count", 0)),
            )
            return {
                "rankings": [
                    {
                        "vendor_name": name,
                        "rank": i + 1,
                        "strengths": [],
                        "weaknesses": [],
                        "verdict": "Review - AI comparison unavailable",
                    }
                    for i, (name, _) in enumerate(fallback_rankings)
                ],
                "recommended_vendor": fallback_rankings[0][0] if fallback_rankings else "",
                "comparison_summary": f"Automated comparison unavailable ({str(e)}). Ranked by compliance score as a fallback.",
            }