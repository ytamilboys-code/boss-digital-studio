#!/usr/bin/env python3
"""Generate a bilingual, evidence-labelled daily offers/opportunities report."""
from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def make_report(report_date: str) -> dict:
    config = json.loads((ROOT / "config/opportunities_and_offers.json").read_text(encoding="utf-8"))
    result = {
        "report_date": report_date,
        "timezone": config.get("timezone", "Asia/Kolkata"),
        "title": "Free-entry Google AI/Gemini offers, hackathons & creator monetization tracker",
        "title_ta": "இலவச Google AI/Gemini வாய்ப்புகள், ஹேக்கத்தான்கள் மற்றும் படைப்பாளர் வருமான கண்காணிப்பு",
        "policy": "No earnings, awards, approvals, submissions or guaranteed income are inferred. Offer terms can change; check linked primary sources.",
        "items": config["items"],
    }
    # Reflect whether the requested VaakFlow deliverables actually exist locally.
    hackathon = next(item for item in result["items"] if item["id"] == "build-with-gemini-2026")
    project = Path(hackathon["project_path"])
    artifacts = ["VaakFlow_BuildWithGemini_IdeaDeck.pdf", "VaakFlow_Project_Details_Tamil.pdf", "submission_answers.json"]
    state = {name: (project / name).is_file() for name in artifacts}
    hackathon["local_artifacts"] = state
    hackathon["claimed_project_status"] = (
        "Two project PDFs are present; submission_answers.json is missing locally. Portal submission is not verified."
        if not state["submission_answers.json"] else
        "Requested project files are present locally; portal submission is not verified."
    )
    result["automated_vs_user_action"] = {
        "automated": "This script checks local files, loads evidence/config, and writes JSON/Markdown. It does not register, submit, publish, connect accounts, or create payments. / இந்த script உள்ளூர் கோப்புகளைச் சரிபார்த்து அறிக்கையை உருவாக்கும்; பதிவு, சமர்ப்பிப்பு, வெளியீடு அல்லது பணப்பரிவர்த்தனை செய்யாது.",
        "user_action": "User must submit the hackathon idea, connect/verify monetization accounts, publish content, and complete any application, policy and fulfillment steps. / Hackathon idea-வைச் சமர்ப்பித்தல், monetization கணக்குகளை இணைத்தல்/சரிபார்த்தல், உள்ளடக்க வெளியீடு, விண்ணப்பம் மற்றும் ஆர்டர் நிறைவேற்றம் ஆகியவை பயனர் செய்ய வேண்டியவை."
    }
    return result


def render_markdown(report: dict) -> str:
    lines = [f"# {report['title_ta']} / {report['title']}", "", f"**Date:** {report['report_date']} ({report['timezone']})", "",
             "> No income or approval is claimed. Terms and eligibility may change; confirm with the linked source.", ""]
    for item in report["items"]:
        lines += [f"## {item['title']}", "", f"**Verified status / சரிபார்த்த நிலை:** {item['verified_status']}"]
        if item.get("deadline"):
            lines.append(f"**Deadline:** {item['deadline']} (IST)")
        if item.get("local_artifacts"):
            lines.append("**Local files / உள்ளூர் கோப்புகள்:** " + ", ".join(f"{k}: {'present' if v else 'MISSING'}" for k, v in item["local_artifacts"].items()))
        lines += ["", "**Automated / தானியங்கு:**"] + [f"- {step}" for step in item.get("automated_steps", [])]
        lines += ["", "**User action / பயனர் செய்ய வேண்டியது:**"]
        tamil_steps = item.get("user_steps_ta", [])
        for index, step in enumerate(item.get("user_steps", [])):
            lines.append(f"- **EN:** {step}")
            if index < len(tamil_steps):
                lines.append(f"  - **TA:** {tamil_steps[index]}")
        lines += ["", "**Sources:**"] + [f"- [{url}]({url})" for url in item.get("sources", [])] + [""]
    lines += ["## Automation boundary / தானியக்கத்தின் வரம்பு", "", report["automated_vs_user_action"]["automated"], "", report["automated_vs_user_action"]["user_action"], ""]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", default=date.today().isoformat())
    args = parser.parse_args()
    date.fromisoformat(args.date)
    report = make_report(args.date)
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    (out / "opportunities_daily_update.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "opportunities_daily_update.md").write_text(render_markdown(report), encoding="utf-8")
    print(f"Wrote {out / 'opportunities_daily_update.json'}")
    print(f"Wrote {out / 'opportunities_daily_update.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
