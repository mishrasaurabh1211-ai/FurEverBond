from backend.app.models.schemas import CaregiverVerification


def evaluate_verification(v: CaregiverVerification) -> tuple[bool, list[str]]:
    reasons: list[str] = []

    if not v.consent_signed:
        reasons.append("Signed screening consent is required before verification.")
    if v.kyc_status != "pass":
        reasons.append(f"KYC status is '{v.kyc_status}' (must be 'pass').")
    if v.background_status != "pass":
        reasons.append(f"Background/police check is '{v.background_status}' (must be 'pass').")
    if v.violence_flag:
        reasons.append("Disqualifying violence/abuse flag present.")
    if v.fitness_clearance_status != "pass":
        reasons.append(f"Fitness/substance clearance is '{v.fitness_clearance_status}'.")
    if v.medical_clearance_status != "pass":
        reasons.append(f"Medical care-fitness clearance is '{v.medical_clearance_status}'.")
    if v.references_verified_count < 2:
        reasons.append(f"Only {v.references_verified_count}/2 references verified.")

    if v.home_check_status != "pass" or v.home_inspection is None:
        reasons.append("Home & pet-enclosure inspection not passed.")
    else:
        hi = v.home_inspection
        if not (hi.fenced_or_secured and hi.hazards_cleared and hi.dedicated_pet_space):
            reasons.append("Home inspection failed safety criteria (fencing/hazards/dedicated space).")
        if hi.cleanliness_score < 0.75:
            reasons.append(f"Home cleanliness score {hi.cleanliness_score:.2f} is below 0.75 threshold.")

    return (len(reasons) == 0), reasons
