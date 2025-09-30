import React, { useEffect, useState } from 'react';
import dayjs from 'dayjs';
import relativeTime from 'dayjs/plugin/relativeTime';

dayjs.extend(relativeTime);

import AppShell from '../components/AppShell.jsx';
import api from '../services/api.js';

export default function DashboardPage() {
  const [moodLogs, setMoodLogs] = useState([]);
  const [plan, setPlan] = useState(null);
  const [meditations, setMeditations] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const [moodRes, planRes, meditationRes] = await Promise.all([
          api.get('/wellness/mood'),
          api.get('/wellness/plan'),
          api.get('/wellness/meditations')
        ]);
        setMoodLogs(moodRes.data);
        setPlan(planRes.data);
        setMeditations(meditationRes.data.suggested ?? []);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  if (loading) {
    return <div className="flex h-screen items-center justify-center text-slate-600">Loading insights…</div>;
  }

  return (
    <AppShell>
      <section className="grid gap-6 md:grid-cols-2">
        <div className="rounded-2xl bg-white p-6 shadow">
          <h2 className="text-lg font-semibold text-slate-800">Mood trends</h2>
          <p className="mt-1 text-sm text-slate-500">Your recent check-ins help personalize coping strategies.</p>
          <ul className="mt-4 space-y-3">
            {moodLogs.slice(0, 5).map((log) => (
              <li key={log.id} className="flex items-center justify-between rounded-lg bg-slate-50 px-4 py-3">
                <div>
                  <p className="text-sm font-medium text-slate-700">{log.mood}</p>
                  <p className="text-xs text-slate-500">Logged {dayjs(log.created_at).fromNow()}</p>
                </div>
                <span className="rounded-full bg-primary/10 px-3 py-1 text-xs text-primary">Intensity {log.intensity}</span>
              </li>
            ))}
            {moodLogs.length === 0 && <p className="text-sm text-slate-500">No mood data yet. Add your first entry in the Mood Journal.</p>}
          </ul>
        </div>
        <div className="rounded-2xl bg-white p-6 shadow">
          <h2 className="text-lg font-semibold text-slate-800">This week&apos;s wellness focus</h2>
          <p className="mt-1 text-sm text-slate-500">Personalized micro-goals curated with CBT techniques.</p>
          <ul className="mt-4 space-y-2">
            {plan?.goals?.weekly_focus?.map((item) => (
              <li key={item} className="rounded-lg border border-slate-200 px-4 py-2 text-sm text-slate-700">{item}</li>
            ))}
          </ul>
          <div className="mt-6 rounded-lg bg-primary/10 p-4 text-sm text-primary">
            Generated {plan?.goals?.generated_at && dayjs(plan.goals.generated_at).format('DD MMM, HH:mm')} ·
            Review your plan in the Wellness tab.
          </div>
        </div>
        <div className="rounded-2xl bg-white p-6 shadow md:col-span-2">
          <h2 className="text-lg font-semibold text-slate-800">Recommended meditations</h2>
          <div className="mt-4 grid gap-4 md:grid-cols-3">
            {meditations.map((track) => (
              <article key={track.title} className="rounded-xl border border-slate-200 p-4">
                <h3 className="text-base font-medium text-slate-700">{track.title}</h3>
                <p className="mt-1 text-xs text-slate-500">{track.category}</p>
                <p className="mt-3 text-sm text-slate-600">Duration: {track.duration_minutes} min</p>
                <a
                  href={track.media_url}
                  target="_blank"
                  rel="noreferrer"
                  className="mt-4 inline-flex items-center text-sm text-primary hover:underline"
                >
                  Start session
                </a>
              </article>
            ))}
          </div>
        </div>
      </section>
    </AppShell>
  );
}
