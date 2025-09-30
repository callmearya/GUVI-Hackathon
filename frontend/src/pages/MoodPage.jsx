import React, { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import dayjs from 'dayjs';
import AppShell from '../components/AppShell.jsx';
import api from '../services/api.js';

export default function MoodPage() {
  const { register, handleSubmit, reset, formState } = useForm({
    defaultValues: { mood: 'balanced', intensity: 5, note: '' }
  });
  const [entries, setEntries] = useState([]);
  const [saving, setSaving] = useState(false);

  async function loadEntries() {
    const response = await api.get('/wellness/mood');
    setEntries(response.data);
  }

  useEffect(() => {
    loadEntries();
  }, []);

  const onSubmit = handleSubmit(async (values) => {
    setSaving(true);
    try {
      await api.post('/wellness/mood', values);
      reset();
      await loadEntries();
    } finally {
      setSaving(false);
    }
  });

  return (
    <AppShell>
      <div className="grid gap-6 md:grid-cols-[1.2fr,1fr]">
        <section className="rounded-2xl bg-white p-6 shadow">
          <h2 className="text-lg font-semibold text-slate-800">Record your mood</h2>
          <p className="mt-1 text-sm text-slate-500">Daily reflections train the AI to adapt your coping tools.</p>
          <form onSubmit={onSubmit} className="mt-4 space-y-4">
            <label className="text-sm font-medium text-slate-600">
              Mood
              <select
                className="mt-1 w-full rounded-lg border border-slate-200 px-3 py-2 focus:border-primary focus:outline-none"
                {...register('mood', { required: true })}
              >
                <option value="balanced">Balanced</option>
                <option value="sad">Sad</option>
                <option value="anxious">Anxious</option>
                <option value="stressed">Stressed</option>
                <option value="hopeful">Hopeful</option>
              </select>
            </label>
            <label className="text-sm font-medium text-slate-600">
              Intensity
              <input
                type="range"
                min="1"
                max="10"
                className="w-full"
                {...register('intensity', { required: true })}
              />
            </label>
            <label className="text-sm font-medium text-slate-600">
              Notes (optional)
              <textarea
                rows="3"
                className="mt-1 w-full rounded-lg border border-slate-200 px-3 py-2 focus:border-primary focus:outline-none"
                {...register('note')}
                maxLength={500}
              />
            </label>
            <button
              type="submit"
              disabled={saving || formState.isSubmitting}
              className="rounded-lg bg-primary px-4 py-2 text-white transition hover:bg-primary/90 disabled:opacity-50"
            >
              {saving ? 'Saving…' : 'Save mood check-in'}
            </button>
          </form>
        </section>
        <aside className="rounded-2xl bg-white p-6 shadow">
          <h3 className="text-sm font-semibold text-slate-700">Recent entries</h3>
          <ul className="mt-4 space-y-3">
            {entries.map((entry) => (
              <li key={entry.id} className="rounded-xl border border-slate-200 px-4 py-3 text-sm text-slate-700">
                <p className="font-medium">{entry.mood}</p>
                <p className="text-xs text-slate-500">Logged {dayjs(entry.created_at).format('DD MMM, HH:mm')}</p>
                <p className="mt-2 text-xs text-slate-500">Intensity {entry.intensity}</p>
                {entry.note && <p className="mt-1 text-xs text-slate-500">{entry.note}</p>}
              </li>
            ))}
            {entries.length === 0 && <li className="text-xs text-slate-500">No entries yet.</li>}
          </ul>
        </aside>
      </div>
    </AppShell>
  );
}
