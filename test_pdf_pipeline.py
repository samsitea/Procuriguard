# test_pdf_pipeline.py
from app.services.compliance_orchestrator import ComplianceOrchestrator
from app.services.document_processor import DocumentProcessor

rfp_text = DocumentProcessor.process_document("samples/test_rfp.pdf")
vendor_a_text = DocumentProcessor.process_document("samples/vendor_a.pdf")
vendor_b_text = DocumentProcessor.process_document("samples/vendor_b.pdf")

assert rfp_text and vendor_a_text and vendor_b_text, "One or more PDFs failed to extract text — check the file paths/format"

orch = ComplianceOrchestrator()
result = orch.analyze_multi_vendor(rfp_text, {"Vendor A": vendor_a_text, "Vendor B": vendor_b_text})

if result.get("error"):
    print("ERROR:", result["error"])
else:
    print("CLAUSES EXTRACTED:", len(result["clauses"]))
    print("RECOMMENDED VENDOR:", result["comparison"]["recommended_vendor"])
    print()
    print("COMPARISON SUMMARY:")
    print(result["comparison"]["comparison_summary"])
    print()
    print("EXECUTIVE REPORT:")
    print(result["report"]["narrative_summary"])
    print()
    print("REMEDIATION ITEMS:", len(result["report"]["remediation_plan"]))