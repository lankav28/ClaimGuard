
import json
from datetime import datetime, timezone

from cybersecurity.metadata_analyzer import analyze_image


def generate_evidence_report(file_path, output_path):
    """Generate a structured cybersecurity evidence report."""

    analysis = analyze_image(file_path)

    report = {
        "report_title": "ClaimGuard Cybersecurity Evidence Report",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "evidence": {
            "filename": analysis["filename"],
            "format": analysis["format"],
            "dimensions": analysis["dimensions"],
            "file_size_bytes": analysis["file_size_bytes"]
        },
        "integrity": {
            "algorithm": "SHA-256",
            "hash": analysis["sha256"]
        },
        "metadata": analysis["exif"],
        "warnings": analysis["warnings"],
        "verification_status": analysis["metadata_status"]
    }

    with open(output_path, "w", encoding="utf-8") as report_file:
        json.dump(report, report_file, indent=4)

    return report
