def calculate_score(results):
    score = 0

    if results["edge_anomaly"]:
        score += 22

    if results["noise_anomaly"]:
        score += 22

    if not results["text_contrast_sufficient"]:
        score += 18

    if results["brightness_issue"]:
        score += 10

    if results["patch_region_anomaly"]:
        score += 18

    return min(score, 100)
