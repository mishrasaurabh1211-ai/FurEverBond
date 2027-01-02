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
          (e: { event_type?: string; payload?: { pet_id?: string; amount?: number; amount_inr?: number } }) =>
            e.event_type === "DONATION" && (!e.payload?.pet_id || e.payload.pet_id === petId)
        );
        if (donationEntries.length > 0) {
          const extra = donationEntries.reduce(
            (sum: number, e: { payload?: { amount?: number; amount_inr?: number } }) =>
              sum + Number(e.payload?.amount_inr ?? e.payload?.amount ?? 0),
            0
          );
          setRaised(baseRaised + extra);
          setDonors(baseDonors + donationEntries.length);
        }
      })
      .catch(() => {});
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
            amount_inr: finalAmount,
            currency: "INR",
            allocation_mode: "direct",
            note: `Direct virtual adoption sponsorship for ${petName}`,
          },
        }),
      });

      setRaised((r) => r + finalAmount);
      setDonors((d) => d + 1);
      setStatusMsg(
        resp.ok
          ? `Direct sponsorship: ₹${finalAmount.toLocaleString("en-IN")} recorded for ${petName} (${petId}) in SHA-256 ledger.`
          : `Sponsored ₹${finalAmount.toLocaleString("en-IN")} for ${petName} (local fallback).`
      );
      if (resp.ok) onDonated?.();
    } catch {
      setRaised((r) => r + finalAmount);
      setDonors((d) => d + 1);
      setStatusMsg(`Sponsored ₹${finalAmount.toLocaleString("en-IN")} for ${petName} (offline demo mode).`);
    } finally {
      setBusy(false);
    }
  }

  async function handleAutoAllot() {
    if (amount <= 0) return;
    setBusy(true);
    setStatusMsg(null);

    try {
      const resp = await fetch("/api/ledger/donate/auto-allot", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          donor_name: donorName.trim() || "Anonymous Sponsor",
          amount_inr: amount,
        }),
      });

      if (resp.ok) {
        const data = await resp.json();
        const chosen = data.allocated_pet_id;
        if (chosen === petId) {
          setRaised((r) => r + amount);
          setDonors((d) => d + 1);
        }
        setStatusMsg(
          `No-Pet-Ignored Pool: Your ₹${amount.toLocaleString("en-IN")} was fairly allotted to ${chosen} (now ₹${Number(
            data.new_raised_inr
          ).toLocaleString("en-IN")} / ₹${Number(data.goal_inr).toLocaleString("en-IN")}) and hash-chained!`
        );
        onDonated?.();
      } else {
        setStatusMsg("Auto-allot endpoint unavailable — restart backend and try again.");
      }
    } catch {
      setStatusMsg("Could not reach backend for auto-allot.");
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
            ₹{raised.toLocaleString("en-IN")} raised of ₹{goalAmount.toLocaleString("en-IN")} · {donors} co-sponsors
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
          {busy ? "Recording..." : `Adopt & Sponsor ${petName} (₹${amount})`}
        </button>
        <button
          type="button"
          disabled={busy}
          onClick={handleAutoAllot}
          style={{
            padding: "7px 14px",
            borderRadius: 8,
            border: "none",
            background: "#2563eb",
            color: "#ffffff",
            fontWeight: 600,
            fontSize: 13,
            cursor: "pointer",
          }}
        >
          Auto-Allot a Pet (No Pet Ignored)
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
        <div style={{ marginTop: 10, fontSize: 12, color: "#1e3a8a", fontWeight: 500 }}>
          {statusMsg}
        </div>
      )}
    </div>
  );
}


