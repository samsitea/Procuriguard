"""
Compliance Orchestrator
Coordinates the three-agent pipeline: Compliance → Reasoning → Risk
"""

from typing import Dict, List, Optional
from app.agents.compliance_agent import ComplianceAgent
from app.config.settings import GOOGLE_API_KEY
from app.agents.reasoning_agent import ReasoningAgent
from app.agents.risk_agent import RiskAgent
from app.agents.comparison_agent import ComparisonAgent
from app.agents.report_agent import ReportAgent


class ComplianceOrchestrator:
    """Orchestrates the five-agent compliance analysis pipeline:
    Compliance -> Reasoning -> Risk -> (Comparison, if multi-vendor) -> Report
    """

    def __init__(self):
        if not GOOGLE_API_KEY:
            raise RuntimeError(
                "GOOGLE_API_KEY not found. Please create a .env file with GOOGLE_API_KEY=your_api_key_here"
            )
        self.compliance_agent = ComplianceAgent(api_key=GOOGLE_API_KEY)
        self.reasoning_agent = ReasoningAgent()
        self.risk_agent = RiskAgent()
        self.comparison_agent = ComparisonAgent()
        self.report_agent = ReportAgent()

    def analyze(self, rfp_text: str, vendor_text: str, vendor_name: str = "Vendor",
                generate_report: bool = True) -> Dict:
        """
        Run the complete single-vendor compliance analysis pipeline.

        Returns:
        {
            "clauses": [...],   # Extracted clauses
            "results": [...],   # Compliance analysis with risk assessment
            "summary": {...},   # Overall summary and scores
            "report": {...}     # Executive narrative report + remediation plan (Agent 5)
        }
        """
        # Validate inputs
        if not rfp_text or not rfp_text.strip():
            return {
                "clauses": [], "results": [], "summary": {"error": "RFP text is required and cannot be empty"}
            }

        if not vendor_text or not vendor_text.strip():
            return {
                "clauses": [], "results": [], "summary": {"error": "Vendor text is required and cannot be empty"}
            }

        try:
            # Step 1: Extract clauses from RFP
            print("Step 1: Extracting compliance clauses from RFP...")
            clauses = self.compliance_agent.extract_clauses(rfp_text)

            if not clauses:
                return {
                    "clauses": [], "results": [],
                    "summary": {
                        "error": "Failed to extract clauses from RFP. Please ensure the RFP contains mandatory requirements."}
                }

            # Step 2: Analyze vendor compliance
            print("Step 2: Analyzing vendor compliance...")
            compliance_results = self.reasoning_agent.analyze_compliance(clauses, vendor_text)

            # Step 3: Assess risks
            print("Step 3: Assessing risks...")
            final_results = self.risk_agent.assess_risks(compliance_results, clauses)

            # Step 4: Generate summary
            summary = self._generate_summary(final_results, clauses)

            # Step 5: Executive report (Agent 5)
            report = None
            if generate_report and not summary.get("error"):
                print("Step 5: Generating executive report...")
                report = self.report_agent.generate_report(summary, final_results, vendor_name=vendor_name)

            return {
                "clauses": clauses,
                "results": final_results,
                "summary": summary,
                "report": report,
            }
        except Exception as e:
            print(f"Error in compliance analysis: {e}")
            return {
                "clauses": [], "results": [], "summary": {"error": f"Analysis failed: {str(e)}"}
            }

    def analyze_multi_vendor(self, rfp_text: str, vendor_texts: Dict[str, str]) -> Dict:
        """
        Run the full pipeline for 2+ vendors against the same RFP, then compare them
        (Agent 4) and produce one combined executive report (Agent 5).

        vendor_texts: {vendor_name: vendor_text}

        Returns:
        {
            "clauses": [...],
            "vendors": {vendor_name: {"results": [...], "summary": {...}}},
            "comparison": {...},   # Agent 4 output
            "report": {...}        # Agent 5 output, written across all vendors
        }
        """
        if not rfp_text or not rfp_text.strip():
            return {"error": "RFP text is required and cannot be empty"}
        if not vendor_texts or len(vendor_texts) < 2:
            return {"error": "At least two vendors are required for comparison"}

        try:
            print("Step 1: Extracting compliance clauses from RFP...")
            clauses = self.compliance_agent.extract_clauses(rfp_text)
            if not clauses:
                return {"error": "Failed to extract clauses from RFP."}

            vendors: Dict[str, Dict] = {}
            for name, text in vendor_texts.items():
                if not text or not text.strip():
                    continue
                print(f"Analyzing vendor: {name}...")
                compliance_results = self.reasoning_agent.analyze_compliance(clauses, text)
                final_results = self.risk_agent.assess_risks(compliance_results, clauses)
                summary = self._generate_summary(final_results, clauses)
                vendors[name] = {"results": final_results, "summary": summary}

            if len(vendors) < 2:
                return {"error": "At least two vendors with valid text are required for comparison"}

            # Step 4: Compare vendors
            print("Step 4: Comparing vendors...")
            comparison = self.comparison_agent.compare(
                vendor_summaries={n: v["summary"] for n, v in vendors.items()},
                vendor_results={n: v["results"] for n, v in vendors.items()},
            )

            # Step 5: Executive report across all vendors, anchored on the recommended one
            print("Step 5: Generating executive report...")
            top_vendor = comparison.get("recommended_vendor") or next(iter(vendors))
            report = self.report_agent.generate_report(
                summary=vendors[top_vendor]["summary"],
                results=vendors[top_vendor]["results"],
                vendor_name=top_vendor,
                comparison=comparison,
            )

            return {
                "clauses": clauses,
                "vendors": vendors,
                "comparison": comparison,
                "report": report,
            }
        except Exception as e:
            print(f"Error in multi-vendor analysis: {e}")
            return {"error": f"Analysis failed: {str(e)}"}

    def _generate_summary(self, results: List[Dict], clauses: List[Dict]) -> Dict:
        """Generate overall compliance summary and scores."""
        total_clauses = len(clauses)
        if total_clauses == 0:
            return {
                "total_clauses": 0,
                "compliance_score": 0,
                "high_risk_count": 0,
                "medium_risk_count": 0,
                "low_risk_count": 0,
                "recommendation": "Unable to analyze"
            }

        # Count compliance status
        compliant_count = sum(1 for r in results if r.get("status") == "Compliant")
        non_compliant_count = sum(1 for r in results if r.get("status") == "Non-Compliant")
        partial_count = sum(1 for r in results if r.get("status") == "Partial")

        # Count risk levels
        high_risk = sum(1 for r in results if r.get("risk_level") == "High")
        medium_risk = sum(1 for r in results if r.get("risk_level") == "Medium")
        low_risk = sum(1 for r in results if r.get("risk_level") == "Low")

        # Calculate compliance score (percentage)
        compliance_score = (compliant_count / total_clauses) * 100 if total_clauses > 0 else 0

        # Generate recommendation
        if high_risk > 0:
            recommendation = "Reject - High-risk non-compliance issues"
        elif non_compliant_count > total_clauses * 0.2:  # More than 20% non-compliant
            recommendation = "Reject - Significant compliance gaps"
        elif high_risk == 0 and non_compliant_count == 0:
            recommendation = "Accept - Full compliance"
        elif partial_count > 0 or medium_risk > 0:
            recommendation = "Accept with Conditions - Review flagged items"
        else:
            recommendation = "Review - Manual assessment recommended"

        return {
            "total_clauses": total_clauses,
            "compliant_count": compliant_count,
            "non_compliant_count": non_compliant_count,
            "partial_count": partial_count,
            "compliance_score": round(compliance_score, 1),
            "high_risk_count": high_risk,
            "medium_risk_count": medium_risk,
            "low_risk_count": low_risk,
            "recommendation": recommendation
        }