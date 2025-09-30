import React, { useEffect, useMemo, useRef, useState } from 'react';
import AppShell from '../components/AppShell.jsx';
import api from '../services/api.js';

const MAX_SESSION_SECONDS = 60 * 60;

function formatDuration(seconds) {
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

export default function ChatPage() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [sessionId, setSessionId] = useState(null);
  const [assessment, setAssessment] = useState(null);
  const [contacts, setContacts] = useState({});
  const [remainingSeconds, setRemainingSeconds] = useState(MAX_SESSION_SECONDS);
  const [isSending, setIsSending] = useState(false);
  const containerRef = useRef(null);

  useEffect(() => {
    const interval = setInterval(() => {
      setRemainingSeconds((prev) => (prev > 0 ? prev - 1 : 0));
    }, 1000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (containerRef.current) {
      containerRef.current.scrollTop = containerRef.current.scrollHeight;
    }
  }, [messages]);

  const canSend = useMemo(() => input.trim().length > 0 && !isSending && remainingSeconds > 0, [input, isSending, remainingSeconds]);

  async function handleSend(event) {
    event.preventDefault();
    if (!canSend) return;
    const content = input.trim();
    setMessages((prev) => [...prev, { role: 'user', content }]);
    setInput('');
    setIsSending(true);
    try {
      const response = await api.post('/conversation/message', {
        message: content,
        session_id: sessionId,
        metadata: { client_timestamp: new Date().toISOString() }
      });
      setSessionId(response.data.session_id);
      if (typeof response.data.remaining_seconds === 'number') {
        setRemainingSeconds(response.data.remaining_seconds);
      }
      setAssessment(response.data.assessment);
      setContacts(response.data.emergency_contacts || {});
      setMessages((prev) => [...prev, { role: 'assistant', content: response.data.reply }]);
      if (response.data.escalated) {
        setMessages((prev) => [
          ...prev,
          {
            role: 'system',
            content: 'A crisis responder has been alerted. Here are emergency contacts if you need immediate help.'
          }
        ]);
      }
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'system',
          content: error.response?.data?.error ?? 'We could not process your request. Please try again.'
        }
      ]);
    } finally {
      setIsSending(false);
    }
  }

  return (
    <AppShell>
      <div className="grid gap-6 md:grid-cols-[2fr,1fr]">
        <section className="flex h-[70vh] flex-col rounded-2xl bg-white shadow">
          <header className="flex items-center justify-between border-b border-slate-200 px-6 py-4">
            <div>
              <h2 className="text-lg font-semibold text-slate-800">Therapy Companion</h2>
              <p className="text-xs text-slate-500">Secure, 60-minute sessions · CBT-informed support</p>
            </div>
            <div className={`rounded-full px-3 py-1 text-sm font-medium ${remainingSeconds > 0 ? 'bg-primary/10 text-primary' : 'bg-red-100 text-red-600'}`}>
              {remainingSeconds > 0 ? `Time left ${formatDuration(remainingSeconds)}` : 'Session ended'}
            </div>
          </header>
          <div ref={containerRef} className="flex-1 space-y-4 overflow-y-auto px-6 py-4">
            {messages.map((message, index) => (
              <div
                key={`${message.role}-${index}`}
                className={
                  message.role === 'user'
                    ? 'ml-auto max-w-xl rounded-2xl bg-primary px-4 py-3 text-sm text-white'
                    : message.role === 'assistant'
                      ? 'max-w-xl rounded-2xl bg-slate-100 px-4 py-3 text-sm text-slate-800'
                      : 'mx-auto max-w-md rounded-xl bg-amber-50 px-4 py-3 text-xs text-amber-700'
                }
              >
                {message.content}
              </div>
            ))}
            {messages.length === 0 && (
              <p className="text-sm text-slate-500">Share how you&apos;re feeling to begin your guided session.</p>
            )}
          </div>
          <form onSubmit={handleSend} className="border-t border-slate-200 px-6 py-4">
            <div className="flex items-center gap-3">
              <textarea
                rows="2"
                value={input}
                onChange={(event) => setInput(event.target.value)}
                placeholder="Describe what&apos;s on your mind…"
                className="w-full resize-none rounded-xl border border-slate-200 px-3 py-2 focus:border-primary focus:outline-none"
                maxLength={1800}
                disabled={remainingSeconds <= 0}
              />
              <button
                type="submit"
                disabled={!canSend}
                className="h-11 rounded-xl bg-primary px-5 text-white transition hover:bg-primary/90 disabled:opacity-50"
              >
                {isSending ? 'Sending…' : 'Send'}
              </button>
            </div>
          </form>
        </section>
        <aside className="space-y-6">
          <div className="rounded-2xl bg-white p-6 shadow">
            <h3 className="text-sm font-semibold text-slate-700">Crisis scanner</h3>
            <p className="mt-2 text-xs text-slate-500">Our guardrails watch for high-risk cues under 30 seconds.</p>
            {assessment ? (
              <div className="mt-3 space-y-2 text-sm text-slate-600">
                <p>Severity: <span className="font-medium">{assessment.severity}</span></p>
                <p>Response time: {assessment.response_time_ms} ms</p>
                <p>Indicators: {assessment.indicators?.join(', ') || 'None'}</p>
              </div>
            ) : (
              <p className="mt-3 text-xs text-slate-500">No assessment yet.</p>
            )}
          </div>
          <div className="rounded-2xl bg-white p-6 shadow">
            <h3 className="text-sm font-semibold text-slate-700">Emergency support in India</h3>
            <ul className="mt-3 space-y-2 text-sm text-slate-600">
              {Object.entries(contacts).map(([key, contact]) => (
                <li key={key} className="rounded-lg border border-slate-200 px-3 py-2">
                  <p className="font-medium">{contact.name}</p>
                  <p className="text-xs text-slate-500">{contact.phone}</p>
                </li>
              ))}
              {Object.keys(contacts).length === 0 && (
                <li className="text-xs text-slate-500">Contacts will appear automatically if crisis signals are detected.</li>
              )}
            </ul>
          </div>
        </aside>
      </div>
    </AppShell>
  );
}
