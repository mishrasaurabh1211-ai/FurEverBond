import { useEffect, useState } from 'react'
import './App.css'
import CaregiverSafetyTab from './CaregiverSafetyTab'
import PetAvatar from './PetAvatar'
import CrowdfundingBanner from './CrowdfundingBanner'

type PetState = { mood: number; energy: number; appetite: number; health: number; activity: number }
type Pet = {
  id: string; name: string; species: string; breed: string; age_years: number
  location: string; monthly_budget_inr: number; care_level: string
  health_notes: string; shelter_name: string; state: PetState
}
type MatchResult = {
  target_id: string; target_name: string; score: number; tier: string
  factor_breakdown: Record<string, number>; explanation: string
}
type LedgerEntry = {
  index: number; timestamp_utc: string; event_type: string; actor_role: string
  payload: Record<string, unknown>; entry_hash: string
}

const MOOD_EMOJI: Record<string, string> = {
  energetic: '🐕‍🦺',
  cheerful: '🐶',
  relaxed: '😌',
  tired: '😴',
  needs_attention: '⚠️',
}

function tierClass(tier: string) {
  return tier.toLowerCase()
}

export default function App() {
  const [tab, setTab] = useState<'match' | 'avatar' | 'ledger' | 'campaign' | 'safety'>('match')
  const [pets, setPets] = useState<Pet[]>([])
  const [selectedPetId, setSelectedPetId] = useState('PET-001')

  // Tab 1: Match
  const [sponsorId, setSponsorId] = useState('SP-001')
  const [matches, setMatches] = useState<MatchResult[]>([])

  // Tab 2: Avatar & Care Log
  const [meal, setMeal] = useState(0.9)
  const [walk, setWalk] = useState(45)
  const [rest, setRest] = useState(8)
  const [medGiven, setMedGiven] = useState(false)
  const [healthFlag, setHealthFlag] = useState<'normal' | 'low_energy' | 'unwell'>('normal')
  const [note, setNote] = useState('Playful morning walk and finished breakfast.')
  const [avatarLabel, setAvatarLabel] = useState('cheerful')
  const [avatarCaption, setAvatarCaption] = useState(
    'This reflects caregiver-reported observations only and is not a veterinary assessment or medical diagnosis.'
  )

  // Tab 3: Ledger
  const [chainValid, setChainValid] = useState<boolean>(true)
  const [entries, setEntries] = useState<LedgerEntry[]>([])
  const [expId, setExpId] = useState('EXP-006')
  const [expAmount, setExpAmount] = useState(9500)
  const [expBenchmark, setExpBenchmark] = useState(1100)
  const [expVendor, setExpVendor] = useState('Unknown Clinic')
  const [expHash, setExpHash] = useState('abc106')
  const [lastAnomalyMsg, setLastAnomalyMsg] = useState('')

  // Tab 4: Campaign Studio
  const [campaign, setCampaign] = useState<{
    title: string; appeal_text: string; social_post: string
    used_fallback: boolean; needs_shelter_verification: boolean
  } | null>(null)

  const selectedPet = pets.find((p) => p.id === selectedPetId) || pets[0]

  async function refreshPets() {
    const r = await fetch('/api/pets')
    if (r.ok) setPets(await r.json())
  }

  async function refreshLedger() {
    const r = await fetch('/api/ledger')
    if (r.ok) {
      const data = await r.json()
      setChainValid(data.chain_valid)
      setEntries(data.entries)
    }
  }

  useEffect(() => {
    refreshPets()
    refreshLedger()
  }, [])

  async function runMatch() {
    const r = await fetch('/api/match/pets', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ sponsor_id: sponsorId }),
    })
    if (r.ok) setMatches(await r.json())
  }

  async function submitCareUpdate(e: React.FormEvent) {
    e.preventDefault()
    const r = await fetch(`/api/pets/${selectedPetId}/updates`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        meal_completion: meal,
        walk_minutes: walk,
        rest_hours: rest,
        medication_given: medGiven,
        health_flag: healthFlag,
        caregiver_note: note,
      }),
    })
    if (r.ok) {
      const data = await r.json()
      setAvatarLabel(data.avatar.avatar_mood_label)
      setAvatarCaption(data.avatar.status_caption)
      await refreshPets()
    }
  }

  async function submitExpense(e: React.FormEvent) {
    e.preventDefault()
    const r = await fetch('/api/ledger/expenses', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        id: expId,
        pet_id: selectedPetId,
        category: 'vet',
        amount_inr: expAmount,
        benchmark_inr: expBenchmark,
        vendor: expVendor,
        receipt_hash: expHash,
        submitter_id: 'CG-001',
      }),
    })
    if (r.ok) {
      const data = await r.json()
      setLastAnomalyMsg(
        `${data.expense.id}: ${data.anomaly.payout_action}` +
        (data.anomaly.reasons.length ? ` — ${data.anomaly.reasons.join(' ')}` : '')
      )
      await refreshLedger()
    }
  }

  async function generateCampaign() {
    const r = await fetch('/api/campaigns/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ pet_id: selectedPetId, mode: 'appeal' }),
    })
    if (r.ok) setCampaign(await r.json())
  }

  return (
    <div className="app">
      <header>
        <div>
          <h1>🐾 FurEverBond</h1>
          <p>AI-Powered Pet Sponsorship & Digital Companionship Dashboard</p>
        </div>
        <span className={`pill ${chainValid ? 'ok' : 'danger'}`}>
          Chain Integrity: {chainValid ? 'VERIFIED' : 'TAMPERED'}
        </span>
      </header>

      <CrowdfundingBanner petId={selectedPetId} petName={selectedPet?.name || "Milo"} />
      <div className="tabs">
        <button className={tab === 'match' ? 'active' : ''} onClick={() => setTab('match')}>1. Sponsor Match</button>
        <button className={tab === 'avatar' ? 'active' : ''} onClick={() => setTab('avatar')}>2. Proof-of-Care Avatar</button>
        <button className={tab === 'ledger' ? 'active' : ''} onClick={() => setTab('ledger')}>3. Escrow & Audit Ledger</button>
        <button className={tab === 'campaign' ? 'active' : ''} onClick={() => setTab('campaign')}>4. AI Campaign Launchpad</button>
        <button className={tab === 'safety' ? 'active' : ''} onClick={() => setTab('safety')}>5. Beneficiary Verification</button>
      </div>

      {tab === 'match' && (
        <div>
          <div className="card">
            <label>Select Sponsor ID</label>
            <div style={{ display: 'flex', gap: 10 }}>
              <select value={sponsorId} onChange={(e) => setSponsorId(e.target.value)} style={{ marginBottom: 0 }}>
                <option value="SP-001">SP-001 (Arjun Mehta — Kolkata, INR 5,000/mo, Dog)</option>
                <option value="SP-002">SP-002 (Priya Nair — Bengaluru, INR 3,500/mo, Cat/Dog)</option>
              </select>
              <button className="primary" onClick={runMatch}>Run Match</button>
            </div>
          </div>

          <div className="grid">
            {matches.map((m) => (
              <div className="card" key={m.target_id}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <h3 style={{ margin: 0 }}>{m.target_name} ({m.target_id})</h3>
                  <span className={`pill ${tierClass(m.tier)}`}>{m.tier} · {(m.score * 100).toFixed(0)}%</span>
                </div>
                <p style={{ color: '#5f6c7b', fontSize: '0.9rem' }}>{m.explanation}</p>
                {Object.entries(m.factor_breakdown).map(([k, v]) => (
                  <div className="bar-row" key={k}>
                    <div className="bar-label">
                      <span>{k.replace('_', ' ')}</span>
                      <span>{(v * 100).toFixed(0)}%</span>
                    </div>
                    <div className="bar-track">
                      <div className="bar-fill" style={{ width: `${v * 100}%` }} />
                    </div>
                  </div>
                ))}
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'avatar' && selectedPet && (
        <div className="grid">
          <PetAvatar
            name={selectedPet.name}
            label={avatarLabel}
            caption={avatarCaption}
            onQuickAction={(action) => {
              if (action === 'treat') setMeal((m) => Math.min(1, Number((m + 0.1).toFixed(2))))
              if (action === 'play') setWalk((w) => Math.min(120, w + 10))
              if (action === 'nap') setRest((r) => Math.min(16, r + 1))
              if (action === 'pet') setAvatarLabel('cheerful')
            }}
          />
          <div className="card">
            <label>Active Pet</label>
            <select value={selectedPetId} onChange={(e) => setSelectedPetId(e.target.value)}>
              {pets.map((p) => (
                <option key={p.id} value={p.id}>{p.id} — {p.name} ({p.breed})</option>
              ))}
            </select>
            <div style={{ textAlign: 'center', padding: '16px 0' }}>
              <div style={{ fontSize: '4.5rem' }}>{MOOD_EMOJI[avatarLabel] || '🐾'}</div>
              <span className={`pill ${avatarLabel === 'needs_attention' ? 'danger' : 'ok'}`}>
                {avatarLabel.replace('_', ' ').toUpperCase()}
              </span>
            </div>
            {Object.entries(selectedPet.state).map(([k, v]) => (
              <div className="bar-row" key={k}>
                <div className="bar-label">
                  <span>{k}</span>
                  <span>{(v * 100).toFixed(0)}%</span>
                </div>
                <div className="bar-track">
                  <div className="bar-fill" style={{ width: `${v * 100}%` }} />
                </div>
              </div>
            ))}
            <div className="disclaimer">{avatarCaption}</div>
          </div>

          <form className="card" onSubmit={submitCareUpdate}>
            <h3 style={{ marginTop: 0 }}>Submit Daily Care Update</h3>
            <label>Meal Completion ({Math.round(meal * 100)}%)</label>
            <input type="range" min="0" max="1" step="0.05" value={meal} onChange={(e) => setMeal(Number(e.target.value))} />
            <label>Walk Minutes</label>
            <input type="number" min="0" value={walk} onChange={(e) => setWalk(Number(e.target.value))} />
            <label>Rest Hours</label>
            <input type="number" min="0" step="0.5" value={rest} onChange={(e) => setRest(Number(e.target.value))} />
            <label>Health Flag</label>
            <select value={healthFlag} onChange={(e) => setHealthFlag(e.target.value as 'normal' | 'low_energy' | 'unwell')}>
              <option value="normal">Normal</option>
              <option value="low_energy">Low Energy</option>
              <option value="unwell">Unwell</option>
            </select>
            <label style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <input type="checkbox" checked={medGiven} onChange={(e) => setMedGiven(e.target.checked)} style={{ width: 'auto', margin: 0 }} />
              Medication given
            </label>
            <label style={{ marginTop: 10 }}>Caregiver Note</label>
            <textarea rows={2} value={note} onChange={(e) => setNote(e.target.value)} />
            <button className="primary" type="submit">Update Avatar State</button>
          </form>
        </div>
      )}

      {tab === 'ledger' && (
        <div>
          <div className="kpi-grid">
            <div className="kpi"><div className="label">Ledger Entries</div><div className="value">{entries.length}</div></div>
            <div className="kpi"><div className="label">Flagged / Holds</div><div className="value">{entries.filter((e) => e.event_type === 'EXPENSE_FLAGGED').length}</div></div>
            <div className="kpi"><div className="label">Chain Status</div><div className="value">{chainValid ? 'VERIFIED' : 'TAMPERED'}</div></div>
          </div>

          <form className="card" onSubmit={submitExpense}>
            <h3 style={{ marginTop: 0 }}>Submit Expense (Live Anomaly Check)</h3>
            <div className="grid">
              <div><label>Expense ID</label><input value={expId} onChange={(e) => setExpId(e.target.value)} /></div>
              <div><label>Amount (INR)</label><input type="number" value={expAmount} onChange={(e) => setExpAmount(Number(e.target.value))} /></div>
              <div><label>Benchmark (INR)</label><input type="number" value={expBenchmark} onChange={(e) => setExpBenchmark(Number(e.target.value))} /></div>
              <div><label>Vendor</label><input value={expVendor} onChange={(e) => setExpVendor(e.target.value)} /></div>
              <div><label>Receipt Hash</label><input value={expHash} onChange={(e) => setExpHash(e.target.value)} /></div>
            </div>
            <button className="primary" type="submit">Submit to Audit Ledger</button>
            {lastAnomalyMsg && <div className="disclaimer">{lastAnomalyMsg}</div>}
          </form>

          <div className="card">
            <h3 style={{ marginTop: 0 }}>Append-Only Audit Ledger</h3>
            <table>
              <thead>
                <tr><th>#</th><th>Event</th><th>Role</th><th>Amount (INR)</th><th>Action / Status</th><th>Hash</th></tr>
              </thead>
              <tbody>
                {entries.map((e) => {
                  const flagged = e.event_type === 'EXPENSE_FLAGGED' || e.event_type === 'PAYOUT_HOLD'
                  return (
                    <tr key={e.index} className={flagged ? 'flagged' : ''}>
                      <td>{e.index}</td>
                      <td>{e.event_type}</td>
                      <td>{e.actor_role}</td>
                      <td>{String(e.payload.amount_inr ?? '-')}</td>
                      <td>{String(e.payload.payout_action ?? '-')}</td>
                      <td style={{ fontFamily: 'monospace' }}>{e.entry_hash.slice(0, 10)}…</td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'campaign' && (
        <div className="card">
          <div style={{ display: 'flex', gap: 10, alignItems: 'center', marginBottom: 14 }}>
            <select value={selectedPetId} onChange={(e) => setSelectedPetId(e.target.value)} style={{ marginBottom: 0 }}>
              {pets.map((p) => (
                <option key={p.id} value={p.id}>{p.id} — {p.name}</option>
              ))}
            </select>
            <button className="primary" onClick={generateCampaign}>Generate Campaign Copy</button>
          </div>

          {campaign && (
            <div>
              <div style={{ display: 'flex', gap: 8, marginBottom: 10 }}>
                <span className="pill warn">Pending Shelter Verification</span>
                {campaign.used_fallback && <span className="pill ok">Offline Template Mode</span>}
              </div>
              <h3>{campaign.title}</h3>
              <p>{campaign.appeal_text}</p>
              <div className="disclaimer">
                <strong>Social Post:</strong> {campaign.social_post}
              </div>
              <button
                className="secondary"
                style={{ marginTop: 12 }}
                onClick={() => navigator.clipboard.writeText(campaign.social_post)}
              >
                Copy Social Post
              </button>
            </div>
          )}
        </div>
      )}
      {tab === 'safety' && <CaregiverSafetyTab />}

    </div>
  )
}
