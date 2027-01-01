import { useState } from "react";

type CheckStatus = "pending" | "pass" | "fail";

interface VerificationResult {
  caregiver_id: string;
  overall_verified: boolean;
  failure_reasons: string[];
}

export default function CaregiverSafetyTab() {
  const [caregiverId, setCaregiverId] = useState("CG-001");
  const [reviewerId, setReviewerId] = useState("ADMIN-01");
  const [consentSigned, setConsentSigned] = useState(true);
  const [kycStatus, setKycStatus] = useState<CheckStatus>("pass");
  const [homeCheckStatus, setHomeCheckStatus] = useState<CheckStatus>("pass");
  const [fencedOrSecured, setFencedOrSecured] = useState(true);
  const [hazardsCleared, setHazardsCleared] = useState(true);
  const [dedicatedPetSpace, setDedicatedPetSpace] = useState(true);
  const [cleanlinessScore, setCleanlinessScore] = useState(0.9);
  const [videoHash, setVideoHash] = useState("vid-sha256-001");
  const [inspectorId, setInspectorId] = useState("INSP-01");
  const [backgroundStatus, setBackgroundStatus] = useState<CheckStatus>("pass");
  const [violenceFlag, setViolenceFlag] = useState(false);
  const [fitnessStatus, setFitnessStatus] = useState<CheckStatus>("pass");
  const [medicalStatus, setMedicalStatus] = useState<CheckStatus>("pass");
  const [referencesCount, setReferencesCount] = useState(2);
  const [evidenceHash, setEvidenceHash] = useState("bundle-001");
  const [result, setResult] = useState<VerificationResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit() {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const resp = await fetch("/api/verification/submit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          caregiver_id: caregiverId,
          consent_signed: consentSigned,
          kyc_status: kycStatus,
          home_check_status: homeCheckStatus,
          home_inspection: {
            fenced_or_secured: fencedOrSecured,
            hazards_cleared: hazardsCleared,
            dedicated_pet_space: dedicatedPetSpace,
            cleanliness_score: cleanlinessScore,
            video_walkthrough_hash: videoHash,
            inspector_id: inspectorId,
            notes: "Submitted via Caregiver Safety dashboard.",
          },
          background_status: backgroundStatus,
          violence_flag: violenceFlag,
          fitness_clearance_status: fitnessStatus,
          medical_clearance_status: medicalStatus,
          references_verified_count: referencesCount,
          reviewer_id: reviewerId,
          evidence_bundle_hash: evidenceHash,
        }),
      });
      const data = await resp.json();
      if (!resp.ok) {
        setError(data.detail || "Verification submission failed.");
      } else {
        setResult(data);
      }
    } catch {
      setError("Could not reach backend API.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ maxWidth: 680, margin: "0 auto", padding: 16, border: "1px solid #e2e8f0", borderRadius: 12 }}>
      <h3 style={{ marginTop: 0 }}>Caregiver Verification &amp; Safety Screening</h3>
      <p style={{ fontSize: 13, color: "#64748b", marginTop: 0 }}>
        Records only third-party clearance outcomes and evidence hashes — never raw medical or police files.
      </p>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
        <label>
          Caregiver ID
          <input value={caregiverId} onChange={(e) => setCaregiverId(e.target.value)} style={{ width: "100%" }} />
        </label>
        <label>
          Reviewer ID (cannot self-approve)
          <input value={reviewerId} onChange={(e) => setReviewerId(e.target.value)} style={{ width: "100%" }} />
        </label>

        <label>
          KYC Status
          <select value={kycStatus} onChange={(e) => setKycStatus(e.target.value as CheckStatus)} style={{ width: "100%" }}>
            <option value="pass">pass</option>
            <option value="pending">pending</option>
            <option value="fail">fail</option>
          </select>
        </label>
        <label>
          Background / Police Check
          <select value={backgroundStatus} onChange={(e) => setBackgroundStatus(e.target.value as CheckStatus)} style={{ width: "100%" }}>
            <option value="pass">pass</option>
            <option value="pending">pending</option>
            <option value="fail">fail</option>
          </select>
        </label>

        <label>
          Fitness / Substance Clearance
          <select value={fitnessStatus} onChange={(e) => setFitnessStatus(e.target.value as CheckStatus)} style={{ width: "100%" }}>
            <option value="pass">pass</option>
            <option value="pending">pending</option>
            <option value="fail">fail</option>
          </select>
        </label>
        <label>
          Medical Care-Fitness Clearance
          <select value={medicalStatus} onChange={(e) => setMedicalStatus(e.target.value as CheckStatus)} style={{ width: "100%" }}>
            <option value="pass">pass</option>
            <option value="pending">pending</option>
            <option value="fail">fail</option>
          </select>
        </label>

        <label>
          Home Inspection Status
          <select value={homeCheckStatus} onChange={(e) => setHomeCheckStatus(e.target.value as CheckStatus)} style={{ width: "100%" }}>
            <option value="pass">pass</option>
            <option value="pending">pending</option>
            <option value="fail">fail</option>
          </select>
        </label>
        <label>
          References Verified (min 2)
          <input
            type="number"
            min={0}
            value={referencesCount}
            onChange={(e) => setReferencesCount(Number(e.target.value))}
            style={{ width: "100%" }}
          />
        </label>

        <label>
          Home Cleanliness Score: {cleanlinessScore.toFixed(2)}
          <input
            type="range"
            min={0}
            max={1}
            step={0.05}
            value={cleanlinessScore}
            onChange={(e) => setCleanlinessScore(Number(e.target.value))}
            style={{ width: "100%" }}
          />
        </label>
        <label>
          Inspector ID
          <input value={inspectorId} onChange={(e) => setInspectorId(e.target.value)} style={{ width: "100%" }} />
        </label>

        <label>
          Video Walkthrough Hash
          <input value={videoHash} onChange={(e) => setVideoHash(e.target.value)} style={{ width: "100%" }} />
        </label>
        <label>
          Evidence Bundle Hash
          <input value={evidenceHash} onChange={(e) => setEvidenceHash(e.target.value)} style={{ width: "100%" }} />
        </label>
      </div>

      <div style={{ display: "flex", flexWrap: "wrap", gap: 16, marginTop: 14, fontSize: 14 }}>
        <label><input type="checkbox" checked={consentSigned} onChange={(e) => setConsentSigned(e.target.checked)} /> Consent Signed</label>
        <label><input type="checkbox" checked={fencedOrSecured} onChange={(e) => setFencedOrSecured(e.target.checked)} /> Fenced / Secured</label>
        <label><input type="checkbox" checked={hazardsCleared} onChange={(e) => setHazardsCleared(e.target.checked)} /> Hazards Cleared</label>
        <label><input type="checkbox" checked={dedicatedPetSpace} onChange={(e) => setDedicatedPetSpace(e.target.checked)} /> Dedicated Pet Space</label>
        <label style={{ color: "#b91c1c" }}><input type="checkbox" checked={violenceFlag} onChange={(e) => setViolenceFlag(e.target.checked)} /> Violence / Abuse Flag</label>
      </div>

      <button
        onClick={handleSubmit}
        disabled={loading}
        style={{ marginTop: 16, padding: "10px 18px", background: "#2563eb", color: "#fff", border: "none", borderRadius: 8, cursor: "pointer" }}
      >
        {loading ? "Submitting..." : "Submit Verification"}
      </button>

      {error && (
        <div style={{ marginTop: 12, padding: 10, background: "#fee2e2", color: "#991b1b", borderRadius: 8 }}>
          {error}
        </div>
      )}

      {result && (
        <div
          style={{
            marginTop: 12,
            padding: 12,
            borderRadius: 8,
            background: result.overall_verified ? "#dcfce7" : "#fee2e2",
            color: result.overall_verified ? "#166534" : "#991b1b",
          }}
        >
          <strong>
            {result.overall_verified
              ? `VERIFIED — ${result.caregiver_id} is eligible for matching`
              : `REJECTED — ${result.caregiver_id} failed screening`}
          </strong>
          {result.failure_reasons.length > 0 && (
            <ul style={{ marginBottom: 0, paddingLeft: 20 }}>
              {result.failure_reasons.map((r, idx) => (
                <li key={idx}>{r}</li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}
