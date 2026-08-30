import json
from pathlib import Path
from typing import List, Dict
from app.config import settings
from app.agents.compliance_agent import ComplianceAgent
from app.agents.reasoning_agent import ReasoningAgent
from app.agents.risk_agent import RiskAgent


def prompt_text_from_file_or_stdin(prompt_msg: str) -> str:
    print(prompt_msg)
    path = input("Enter path to text file (leave empty to paste text): ").strip()
    if path:
        p = Path(path)
        if not p.exists():
            print(f"File not found: {p}")
            return prompt_text_from_file_or_stdin(prompt_msg)
        return p.read_text(encoding="utf-8")

    print("Paste text below. End with a single line containing only 'END'.")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)
    return "\n".join(lines)


def pretty_print(obj):
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def main():
    print("Interactive sequential agents — ProcuriGuard ADK")
    # Gather inputs
    rfp_text = prompt_text_from_file_or_stdin("Provide the RFP text (source of mandatory clauses):")
    vendor_text = prompt_text_from_file_or_stdin("Provide the vendor proposal / response text:")

    # Initialize agents
    compliance_agent = ComplianceAgent(api_key=getattr(settings, 'GOOGLE_API_KEY', None))
    reasoning_agent = ReasoningAgent()
    risk_agent = RiskAgent()

    clauses: List[Dict] = []
    compliance_results: List[Dict] = []
    risk_results: List[Dict] = []

    step = 0
    steps = ["extract", "reason", "risk"]

    while step < len(steps):
        action = steps[step]
        print(f"\n=== Step {step+1}/{len(steps)}: {action} ===")

        if action == "extract":
            print("Extracting mandatory clauses from RFP using ComplianceAgent...")
            clauses = compliance_agent.extract_clauses(rfp_text)
            print("Extracted clauses (first 10 shown):")
            pretty_print(clauses[:10])

        elif action == "reason":
            if not clauses:
                print("No clauses found. Run extraction first.")
                step = 0
                continue
            print("Analyzing vendor responses for compliance using ReasoningAgent...")
            compliance_results = reasoning_agent.analyze_compliance(clauses, vendor_text)
            print("Compliance analysis (first 10 shown):")
            pretty_print(compliance_results[:10])

        elif action == "risk":
            if not compliance_results:
                print("No compliance results found. Run analysis first.")
                step = 1
                continue
            print("Assessing risks with RiskAgent...")
            risk_results = risk_agent.assess_risks(compliance_results, clauses)
            print("Risk assessment (first 10 shown):")
            pretty_print(risk_results[:10])

        # After each step, offer controls
        print("\nControls: [c]ontinue  [e]dit input  [r]erun step  [q]uit  [s]how full output")
        cmd = input("Choice: ").strip().lower()
        if cmd == "c" or cmd == "":
            step += 1
            continue
        elif cmd == "r":
            # rerun same step
            continue
        elif cmd == "e":
            # allow editing either RFP or vendor text
            which = input("Edit (r)fp or (v)endor text? ").strip().lower()
            if which == "r":
                rfp_text = prompt_text_from_file_or_stdin("Provide updated RFP text:")
                # reset downstream results
                clauses = []
                compliance_results = []
                risk_results = []
                step = 0
            elif which == "v":
                vendor_text = prompt_text_from_file_or_stdin("Provide updated vendor proposal text:")
                # reset downstream results
                compliance_results = []
                risk_results = []
                step = 1
            else:
                print("Unknown choice; returning to step.")
            continue
        elif cmd == "s":
            # Show full outputs for current step
            if action == "extract":
                pretty_print(clauses)
            elif action == "reason":
                pretty_print(compliance_results)
            elif action == "risk":
                pretty_print(risk_results)
            input("Press Enter to continue...")
            continue
        elif cmd == "q":
            print("Exiting interactive session.")
            break
        else:
            print("Unknown command; continuing to next step.")
            step += 1

    print("\nInteractive run complete. You may inspect outputs programmatically or re-run with edits.")


if __name__ == "__main__":
    main()
