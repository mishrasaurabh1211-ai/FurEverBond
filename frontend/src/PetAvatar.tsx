import { useState } from "react";

interface PetAvatarProps {
  name: string;
  label: string;
  caption: string;
  onQuickAction?: (action: "pet" | "treat" | "play" | "nap") => void;
}

const MOOD_META: Record<
  string,
  { color: string; bg: string; badge: string; mouth: string; eyeScaleY: number; anim: string }
> = {
  cheerful: {
    color: "#16a34a",
    bg: "#dcfce7",
    badge: "Cheerful & Happy",
    mouth: "M 82 108 Q 100 124 118 108",
    eyeScaleY: 1,
    anim: "bounce",
  },
  playful: {
    color: "#2563eb",
    bg: "#dbeafe",
    badge: "Playful & Active",
    mouth: "M 82 107 Q 100 128 118 107",
    eyeScaleY: 1.1,
    anim: "bounce",
  },
  calm: {
    color: "#0d9488",
    bg: "#ccfbf1",
    badge: "Calm & Relaxed",
    mouth: "M 86 110 Q 100 118 114 110",
    eyeScaleY: 0.75,
    anim: "breathe",
  },
  tired: {
    color: "#d97706",
    bg: "#fef3c7",
    badge: "Tired / Resting",
    mouth: "M 88 112 L 112 112",
    eyeScaleY: 0.35,
    anim: "breathe",
  },
  needs_attention: {
    color: "#dc2626",
    bg: "#fee2e2",
    badge: "Needs Attention",
    mouth: "M 86 118 Q 100 106 114 118",
    eyeScaleY: 0.9,
    anim: "pulse",
  },
};

export default function PetAvatar({ name, label, caption, onQuickAction }: PetAvatarProps) {
  const [bubble, setBubble] = useState<string | null>(null);
  const [burst, setBurst] = useState<string | null>(null);
  const [localAnim, setLocalAnim] = useState<string | null>(null);

  const key = label.toLowerCase().replace(/\s+/g, "_");
  const meta = MOOD_META[key] || MOOD_META.calm;

  function trigger(action: "pet" | "treat" | "play" | "nap") {
    const reactions = {
      pet: { msg: `${name} loves the head scratches!`, icon: "❤️", anim: "wiggle" },
      treat: { msg: `Yum! ${name} happily munched a treat.`, icon: "🦴", anim: "bounce" },
      play: { msg: `${name} is zooming around playfully!`, icon: "🎾", anim: "wiggle" },
      nap: { msg: `${name} curled up for a cozy rest.`, icon: "💤", anim: "breathe" },
    }[action];

    setBubble(reactions.msg);
    setBurst(reactions.icon);
    setLocalAnim(reactions.anim);
    onQuickAction?.(action);

    window.setTimeout(() => {
      setBurst(null);
      setLocalAnim(null);
    }, 1100);
  }

  const activeAnim = localAnim || meta.anim;

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        padding: 20,
        borderRadius: 16,
        background: meta.bg,
        border: `2px solid ${meta.color}33`,
        position: "relative",
        transition: "background 0.3s ease",
      }}
    >
      <style>{`
        @keyframes feb-breathe {
          0%, 100% { transform: scale(1); }
          50% { transform: scale(1.03); }
        }
        @keyframes feb-bounce {
          0%, 100% { transform: translateY(0); }
          50% { transform: translateY(-7px); }
        }
        @keyframes feb-wiggle {
          0%, 100% { transform: rotate(0deg); }
          25% { transform: rotate(-4deg); }
          75% { transform: rotate(4deg); }
        }
        @keyframes feb-pulse {
          0%, 100% { transform: scale(1); opacity: 1; }
          50% { transform: scale(0.97); opacity: 0.9; }
        }
        @keyframes feb-wag {
          0%, 100% { transform: rotate(-10deg); }
          50% { transform: rotate(18deg); }
        }
        @keyframes feb-float {
          0% { transform: translateY(0); opacity: 1; }
          100% { transform: translateY(-28px); opacity: 0; }
        }
      `}</style>

      <div
        style={{
          fontSize: 12,
          fontWeight: 600,
          color: meta.color,
          background: "#ffffffcc",
          padding: "4px 12px",
          borderRadius: 999,
          marginBottom: 8,
        }}
      >
        {name} — {meta.badge}
      </div>

      {burst && (
        <div
          style={{
            position: "absolute",
            top: 48,
            fontSize: 28,
            animation: "feb-float 1.1s ease-out forwards",
            pointerEvents: "none",
          }}
        >
          {burst}
        </div>
      )}

      <div
        onClick={() => trigger("pet")}
        title={`Click to pet ${name}`}
        style={{
          cursor: "pointer",
          animation: `feb-${activeAnim} 2s ease-in-out infinite`,
        }}
      >
        <svg width="200" height="190" viewBox="0 0 200 190">
          {/* Wagging tail */}
          <path
            d="M 145 145 Q 178 130 175 105"
            fill="none"
            stroke="#b45309"
            strokeWidth="12"
            strokeLinecap="round"
            style={{
              transformOrigin: "145px 145px",
              animation: "feb-wag 0.8s ease-in-out infinite",
            }}
          />
          {/* Body */}
          <ellipse cx="100" cy="148" rx="48" ry="34" fill="#d97706" />
          <ellipse cx="100" cy="152" rx="28" ry="22" fill="#fde68a" />
          {/* Ears */}
          <ellipse cx="64" cy="64" rx="18" ry="30" transform="rotate(-18 64 64)" fill="#92400e" />
          <ellipse cx="136" cy="64" rx="18" ry="30" transform="rotate(18 136 64)" fill="#92400e" />
          {/* Head */}
          <circle cx="100" cy="92" r="46" fill="#f59e0b" />
          <ellipse cx="100" cy="108" rx="26" ry="18" fill="#fef3c7" />
          {/* Eyes */}
          <g transform={`translate(82, 86) scale(1, ${meta.eyeScaleY})`}>
            <circle cx="0" cy="0" r="6" fill="#1e293b" />
            <circle cx="2" cy="-2" r="2" fill="#fff" />
          </g>
          <g transform={`translate(118, 86) scale(1, ${meta.eyeScaleY})`}>
            <circle cx="0" cy="0" r="6" fill="#1e293b" />
            <circle cx="2" cy="-2" r="2" fill="#fff" />
          </g>
          {/* Nose */}
          <ellipse cx="100" cy="101" rx="7" ry="5" fill="#1e293b" />
          {/* Mouth */}
          <path d={meta.mouth} fill="none" stroke="#1e293b" strokeWidth="3.5" strokeLinecap="round" />
        </svg>
      </div>

      {bubble && (
        <div
          style={{
            marginTop: 6,
            padding: "6px 12px",
            background: "#fff",
            borderRadius: 10,
            fontSize: 13,
            color: "#334155",
            boxShadow: "0 2px 6px rgba(0,0,0,0.06)",
          }}
        >
          {bubble}
        </div>
      )}

      <div style={{ display: "flex", gap: 8, marginTop: 12, flexWrap: "wrap", justifyContent: "center" }}>
        <button type="button" onClick={() => trigger("pet")} style={btnStyle}>
          Pet
        </button>
        <button type="button" onClick={() => trigger("treat")} style={btnStyle}>
          Treat
        </button>
        <button type="button" onClick={() => trigger("play")} style={btnStyle}>
          Play
        </button>
        <button type="button" onClick={() => trigger("nap")} style={btnStyle}>
          Nap
        </button>
      </div>

      <p style={{ fontSize: 11, color: "#64748b", textAlign: "center", marginTop: 10, marginBottom: 0 }}>
        {caption}
      </p>
    </div>
  );
}

const btnStyle: React.CSSProperties = {
  padding: "6px 12px",
  borderRadius: 8,
  border: "1px solid #cbd5e1",
  background: "#ffffff",
  color: "#1e293b",
  fontSize: 13,
  fontWeight: 500,
  cursor: "pointer",
};
