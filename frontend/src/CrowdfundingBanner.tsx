import { useEffect, useState } from "react";

interface CrowdfundingBannerProps {
  petId?: string;
  petName?: string;
  goalAmount?: number;
  baseRaised?: number;
  baseDonors?: number;
  onDonated?: () => void;
}

export default function CrowdfundingBanner({
  petId = "PET-001",
  petName = "Milo",
  goalAmount = 10000,
  baseRaised = 4200,
  baseDonors = 7,
  onDonated,
}: CrowdfundingBannerProps) {
  const [raised, setRaised] = useState(baseRaised);
  const [donors, setDonors] = useState(baseDonors);
  const [amount, setAmount] = useState(500);
  const [donorName, setDonorName] = useState("Anonymous Sponsor");
  const [busy, setBusy] = useState(false);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  useEffect(() => {
    setRaised(baseRaised);
    setDonors(baseDonors);
    fetch("/api/ledger")
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => {
        const entries = Array.isArray(data?.entries) ? data.entries : Array.isArray(data) ? data : [];
        const donationEntries = entries.filter(
          (e: { event_type?: string; payload?: { pet_id?: string; amount?: number } }) =>
            e.event_type === "DONATION" && (!e.payload?.pet_id || e.payload.pet_id === petId)
        );
        if (donationEntries.length > 0) {
          const extra = donationEntries.reduce(
            (sum: number, e: { payload?: { amount?: number } }) => sum + Number(e.payload?.amount || 0),
            0
          );
          setRaised(baseRaised + extra);
          setDonors(baseDonors + donationEntries.length);
        }
      })
      .catch(() => {
        // Keep seeded defaults when offline
      });
  }, [petId, baseRaised, baseDonors]);

  const pct = Math.min(100, Math.round((raised / goalAmount) * 100));

  async function handleDonate(preset?: number) {
    const finalAmount = preset ?? amount;
    if (finalAmount <= 0) return;
    setBusy(true);
    setStatusMsg(null);

    try {
      const resp = await fetch("/api/ledger/append", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          event_type: "DONATION",
          actor: donorName.trim() || "Anonymous Sponsor",
          payload: {
            pet_id: petId,
            pet_name: petName,
            amount: finalAmount,
            currency: "INR",
            note: `Crowdfunding sponsorship for ${petName}`,
          },
        }),
      });

      setRaised((r) => r + finalAmount);
      setDonors((d) => d + 1);

      if (resp.ok) {
        setStatusMsg(`Recorded ₹${finalAmount.toLocaleString("en-IN")} DONATION for ${petName} in the SHA-256 audit ledger.`);
        onDonated?.();
      } else {
        setStatusMsg(`Sponsored ₹${finalAmount.toLocaleString("en-IN")} for ${petName} (updated locally — verify /api/ledger/append route).`);
      }
    } catch {
      setRaised((r) => r + finalAmount);
      setDonors((d) => d + 1);
      setStatusMsg(`Sponsored ₹${finalAmount.toLocaleString("en-IN")} for ${petName} (offline demo mode).`);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div
      style={{
        padding: 16,
        marginBottom: 16,
        borderRadius: 12,
        background: "linear-gradient(135deg, #eff6ff 0%, #f0fdf4 100%)",
        border: "1px solid #bfdbfe",
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", flexWrap: "wrap", gap: 8 }}>
        <div>
          <strong style={{ fontSize: 16, color: "#1e3a8a" }}>
            Live Crowdfunding Goal — {petName} ({petId})
          </strong>
          <div style={{ fontSize: 13, color: "#475569" }}>
            ₹{raised.toLocaleString("en-IN")} raised of ₹{goalAmount.toLocaleString("en-IN")} · {donors} sponsors
          </div>
        </div>
        <span
          style={{
            fontSize: 13,
            fontWeight: 700,
            color: pct >= 100 ? "#166534" : "#1d4ed8",
            background: "#ffffff",
            padding: "4px 10px",
            borderRadius: 999,
            border: "1px solid #cbd5e1",
          }}
        >
          {pct}% funded
        </span>
      </div>

      <div
        style={{
          height: 12,
          borderRadius: 999,
          background: "#dbeafe",
          overflow: "hidden",
          margin: "12px 0",
        }}
      >
        <div
          style={{
            width: `${pct}%`,
            height: "100%",
            borderRadius: 999,
            background: pct >= 100 ? "#16a34a" : "linear-gradient(90deg, #2563eb, #10b981)",
            transition: "width 0.4s ease",
          }}
        />
      </div>

      <div style={{ display: "flex", flexWrap: "wrap", gap: 8, alignItems: "center" }}>
        <input
          value={donorName}
          onChange={(e) => setDonorName(e.target.value)}
          placeholder="Sponsor name"
          style={{ padding: "6px 10px", borderRadius: 8, border: "1px solid #cbd5e1", fontSize: 13, width: 160 }}
        />
        <input
          type="number"
          min={50}
          step={50}
          value={amount}
          onChange={(e) => setAmount(Number(e.target.value))}
          style={{ padding: "6px 10px", borderRadius: 8, border: "1px solid #cbd5e1", fontSize: 13, width: 95 }}
        />
        <button
          type="button"
          disabled={busy}
          onClick={() => handleDonate()}
          style={{
            padding: "7px 14px",
            borderRadius: 8,
            border: "none",
            background: "#16a34a",
            color: "#ffffff",
            fontWeight: 600,
            fontSize: 13,
            cursor: "pointer",
          }}
        >
          {busy ? "Recording..." : `Sponsor ₹${amount}`}
        </button>
        {[250, 500, 1000].map((preset) => (
          <button
            key={preset}
            type="button"
            disabled={busy}
            onClick={() => handleDonate(preset)}
            style={{
              padding: "6px 10px",
              borderRadius: 8,
              border: "1px solid #cbd5e1",
              background: "#ffffff",
              color: "#1e293b",
              fontSize: 12,
              cursor: "pointer",
            }}
          >
            +₹{preset}
          </button>
        ))}
      </div>

      {statusMsg && (
        <div style={{ marginTop: 10, fontSize: 12, color: "#166534", fontWeight: 500 }}>
          {statusMsg}
        </div>
      )}
    </div>
  );
}
