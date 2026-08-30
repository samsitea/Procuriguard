"""
Structured schemas for compliance analysis output.
"""

from pydantic import BaseModel
from typing import List, Optional


class Clause(BaseModel):
    """Extracted clause from RFP."""
    clause_id: str
    type: str  # Legal, Technical, Ethical, Regulatory
    requirement: str
    severity: str  # Mandatory, Recommended, Optional


class ComplianceResult(BaseModel):
    """Compliance analysis result for a single clause."""
    clause_id: str
    vendor_response: str
    status: str  # Compliant, Non-Compliant, Partial
    evidence: str
    confidence: str  # High, Medium, Low


class RiskAssessment(BaseModel):
    """Risk assessment for a compliance result."""
    clause_id: str
    risk_level: str  # High, Medium, Low
    reason: str
    potential_impact: str


class ComplianceAnalysis(BaseModel):
    """Combined compliance result with risk assessment."""
    clause_id: str
    type: str
    requirement: str
    vendor_response: str
    status: str
    evidence: str
    confidence: str
    risk_level: str
    reason: str
    potential_impact: str


class ComplianceSummary(BaseModel):
    """Overall compliance summary."""
    total_clauses: int
    compliant_count: int
    non_compliant_count: int
    partial_count: int
    compliance_score: float  # Percentage
    high_risk_count: int
    medium_risk_count: int
    low_risk_count: int
    recommendation: str


class ComplianceRequest(BaseModel):
    """Request model for compliance analysis."""
    rfp_text: str
    vendor_text: str


class ComplianceResponse(BaseModel):
    """Response model for compliance analysis."""
    result: str  # For now, return as string; can be updated to structured later


class VendorRanking(BaseModel):
    """A single vendor's position in a multi-vendor comparison."""
    vendor_name: str
    rank: int
    compliance_score: float
    high_risk_count: int
    strengths: List[str]
    weaknesses: List[str]
    verdict: str  # Recommended, Acceptable with Conditions, Not Recommended


class ComparisonResult(BaseModel):
    """Output of the Vendor Comparison Agent across 2+ vendors."""
    rankings: List[VendorRanking]
    recommended_vendor: str
    comparison_summary: str


class RemediationItem(BaseModel):
    """A single actionable remediation / negotiation point for a flagged clause."""
    clause_id: str
    issue: str
    recommended_action: str
    priority: str  # Critical, High, Medium, Low


class ExecutiveReport(BaseModel):
    """Output of the Executive Report Agent."""
    narrative_summary: str  # Markdown-formatted executive summary
    key_findings: List[str]
    remediation_plan: List[RemediationItem]
    final_recommendation: str


class MultiVendorRequest(BaseModel):
    """Request model for multi-vendor compliance comparison."""
    rfp_text: str
    vendor_texts: dict  # {vendor_name: vendor_text}