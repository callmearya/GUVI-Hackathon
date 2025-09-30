import React, { useEffect, useState } from 'react';
import AppShell from '../components/AppShell.jsx';
import api from '../services/api.js';

export default function WellnessPage() {
  const [plan, setPlan] = useState(null);
  const [feedback, setFeedback] = useState('');
  const [saving, setSaving] = useState(false);

  async function loadPlan() {
    const response = await api.get('/wellness/plan');
    setPlan(response.data);
  }

  useEffect(() => {
    loadPlan();
  }, []);

  async function submitFeedback(event) {
    event.preventDefault();
    setSaving(true);
    try {
      await api.post('/wellness/plan/feedback', { feedback: { note: feedback } });
      setFeedback('');
      await loadPlan();
    } finally {
      setSaving(false);
    }
  }

  return (
    <AppShell>
      <section className="grid gap-6 md:grid-cols-[1.4fr,1fr]">
        <div className="rounded-2xl bg-white p-6 shadow">
          <h2 className="text-lg font-semibold text-slate-800">Personalized wellness plan</h2>
          <p className="mt-1 text-sm text-slate-500">Grounded in CBT and reviewed weekly by the AI assistant.</p>
          <div className="mt-4 space-y-4 text-sm text-slate-700">
            <div>
              <h3 className="font-medium text-slate-800">Weekly focus</h3>
              <ul className="mt-2 space-y-2">
                {plan?.goals?.weekly_focus?.map((item) => (
                  <li key={item} className="rounded-lg border border-slate-200 px-3 py-2">{item}</li>
                ))}
                {(!plan || plan.goals?.weekly_focus?.length === 0) && <li className="text-xs text-slate-500">No focus items yet.</li>}
              </ul>
            </div>
            <div>
              <h3 className="font-medium text-slate-800">Micro goals</h3>
              <ul className="mt-2 space-y-2">
                {plan?.goals?.micro_goals?.map((goal) => (
                  <li key={goal} className="rounded-lg bg-primary/5 px-3 py-2">{goal}</li>
                ))}
              </ul>
            </div>
          </div>
        </div>
        <form className="rounded-2xl bg-white p-6 shadow" onSubmit={submitFeedback}>
          <h3 className="text-sm font-semibold text-slate-700">Feedback to fine-tune</h3>
          <p className="mt-1 text-xs text-slate-500">Share what worked or what felt challenging.</p>
          <textarea
            value={feedback}
            onChange={(event) => setFeedback(event.target.value)}
            rows="6"
            className="mt-4 w-full rounded-lg border border-slate-200 px-3 py-2 focus:border-primary focus:outline-none"
            placeholder="Example: The breathing exercise helped, but evenings stay tough due to work stress."
          />
          <button
            type="submit"
            disabled={saving || !feedback.trim()}
            className="mt-4 w-full rounded-lg bg-primary px-4 py-2 text-white transition hover:bg-primary/90 disabled:opacity-50"
          >
            {saving ? 'Sharing…' : 'Share feedback'}
          </button>
        </form>
      </section>
    </AppShell>
  );
}
