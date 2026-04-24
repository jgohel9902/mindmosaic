// Main dashboard app
(() => {
  const token = localStorage.getItem('mm_token');
  const email = localStorage.getItem('mm_email');
  if (!token) { location.href = '/login'; return; }

  document.getElementById('user-greeting').textContent = email ? `Hi, ${email}` : '';
  document.getElementById('logout-btn').addEventListener('click', () => {
    localStorage.removeItem('mm_token');
    localStorage.removeItem('mm_email');
    location.href = '/';
  });

  const headers = { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` };
  let chart;

  // Mood slider live value
  const moodInput = document.getElementById('mood');
  const moodValue = document.getElementById('mood-value');
  moodInput.addEventListener('input', () => { moodValue.textContent = moodInput.value; });

  // Entry submit
  document.getElementById('entry-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const payload = {
      content: document.getElementById('content').value,
      mood_score: parseInt(moodInput.value, 10),
      tags: document.getElementById('tags').value,
    };
    const r = await fetch('/api/journal', { method: 'POST', headers, body: JSON.stringify(payload) });
    if (!r.ok) { alert('Failed to save entry'); return; }
    document.getElementById('content').value = '';
    document.getElementById('tags').value = '';
    moodInput.value = 5; moodValue.textContent = 5;
    await refreshAll();
  });

  async function refreshAll() {
    const [entriesRes, insightsRes] = await Promise.all([
      fetch('/api/journal?limit=10', { headers }),
      fetch('/api/insights', { headers }),
    ]);
    if (entriesRes.status === 401 || insightsRes.status === 401) {
      localStorage.clear(); location.href = '/login'; return;
    }
    const entries = await entriesRes.json();
    const insights = await insightsRes.json();
    renderStats(insights);
    renderChart(insights.mood_trend);
    renderObservations(insights.observations);
    renderTagImpacts(insights.tag_impacts);
    renderEntries(entries);
    document.getElementById('crisis-banner').classList.toggle('hidden', !insights.crisis_alert);
  }

  function renderStats(i) {
    const items = [
      { label: 'Entries', value: i.total_entries },
      { label: 'Streak', value: `${i.current_streak_days}d` },
      { label: '7-day mood', value: i.avg_mood_last_7 ?? '—' },
      { label: '30-day mood', value: i.avg_mood_last_30 ?? '—' },
    ];
    document.getElementById('stats').innerHTML = items.map(it => `
      <div class="bg-white rounded-xl shadow-sm border border-slate-200 p-4">
        <div class="text-xs uppercase tracking-wide text-slate-500">${it.label}</div>
        <div class="text-2xl font-bold text-slate-900 mt-1">${it.value}</div>
      </div>
    `).join('');
  }

  function renderChart(trend) {
    const ctx = document.getElementById('mood-chart');
    const labels = trend.map(p => p.date);
    const moods = trend.map(p => p.avg_mood);
    const sentiments = trend.map(p => p.avg_sentiment * 10); // rescale to 0-10 axis

    if (chart) chart.destroy();
    chart = new Chart(ctx, {
      type: 'line',
      data: {
        labels,
        datasets: [
          { label: 'Self-rated mood', data: moods, borderColor: '#4f46e5', backgroundColor: 'rgba(79,70,229,0.1)', tension: 0.3, fill: true },
          { label: 'Sentiment (x10)', data: sentiments, borderColor: '#e11d48', backgroundColor: 'rgba(225,29,72,0.05)', tension: 0.3, borderDash: [4, 4] },
        ],
      },
      options: { scales: { y: { min: 0, max: 10 } } },
    });
  }

  function renderObservations(obs) {
    document.getElementById('observations').innerHTML = obs.length
      ? obs.map(o => `<li class="flex gap-2"><span>💡</span><span>${escape(o)}</span></li>`).join('')
      : '<li class="text-slate-500 italic">Add a few more entries to see insights.</li>';
  }

  function renderTagImpacts(tags) {
    if (!tags.length) {
      document.getElementById('tag-impacts').innerHTML = '<p class="text-slate-500 italic text-sm">Tag your entries to discover what affects your mood.</p>';
      return;
    }
    document.getElementById('tag-impacts').innerHTML = tags.map(t => `
      <div class="flex items-center justify-between border-b border-slate-100 pb-2 last:border-0">
        <div>
          <span class="font-medium text-slate-800">#${escape(t.tag)}</span>
          <span class="text-xs text-slate-500 ml-2">${t.occurrences}x</span>
        </div>
        <span class="impact-${t.impact} text-sm font-semibold">${t.avg_mood}/10 · ${t.impact}</span>
      </div>
    `).join('');
  }

  function renderEntries(entries) {
    document.getElementById('entries-list').innerHTML = entries.length
      ? entries.map(e => `
        <div class="border border-slate-100 rounded-lg p-3">
          <div class="flex justify-between text-xs text-slate-500">
            <span>${new Date(e.created_at).toLocaleString()}</span>
            <span>mood ${e.mood_score}/10 · sentiment ${e.sentiment_compound.toFixed(2)}</span>
          </div>
          <p class="text-slate-700 mt-1 text-sm whitespace-pre-wrap">${escape(e.content)}</p>
          ${e.tags ? `<div class="text-xs text-indigo-600 mt-2">#${escape(e.tags).split(',').map(t=>t.trim()).join(' #')}</div>` : ''}
        </div>`).join('')
      : '<p class="text-slate-500 italic text-sm">No entries yet. Write your first above.</p>';
  }

  function escape(s) {
    return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }

  refreshAll();
})();
