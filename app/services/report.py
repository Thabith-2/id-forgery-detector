def generate_report(score, results):
    status = "Genuine" if score < 40 else "Suspicious"

    return {
        "status": status,
        "risk_score": score,
        "checks": results,
        "remarks": generate_remarks(results),
    }


def generate_remarks(results):
    remarks = []

    if results["edge_anomaly"]:
        remarks.append("Unusual edge / gradient patterns detected")

    if results["noise_anomaly"]:
        remarks.append("Noise / texture variance inconsistent with a typical scan")

    if not results["text_contrast_sufficient"]:
        remarks.append("Low luminance contrast — document detail is weak (not OCR-based)")

    if results["brightness_issue"]:
        remarks.append("Abnormal overall brightness levels")

    if results["patch_region_anomaly"]:
        frac = results.get("patch_outlier_fraction", 0)
        remarks.append(
            f"ML patch analysis: inconsistent regions across the image "
            f"(IsolationForest outlier fraction ≈ {frac:.0%})"
        )

    return remarks
