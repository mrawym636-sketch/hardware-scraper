const siteToggle = document.getElementById('siteToggle');
const searchForm = document.getElementById('searchForm');
const queryInput = document.getElementById('queryInput');
const limitSelect = document.getElementById('limitSelect');
const resultsBySite = document.getElementById('resultsBySite');
const emptyState = document.getElementById('emptyState');
const errorState = document.getElementById('errorState');
const scanline = document.getElementById('scanline');
const statusReadout = document.getElementById('statusReadout');
const exportRow = document.getElementById('exportRow');
const exportCsvBtn = document.getElementById('exportCsv');
const exportExcelBtn = document.getElementById('exportExcel');
const exportJsonBtn = document.getElementById('exportJson');

let activeSites = new Set(
  [...siteToggle.querySelectorAll('.site-btn.is-active')].map(b => b.dataset.site)
);
let lastResults = [];

siteToggle.addEventListener('click', (e) => {
  const btn = e.target.closest('.site-btn');
  if (!btn) return;
  const site = btn.dataset.site;

  if (activeSites.has(site)) {
    if (activeSites.size === 1) return;
    activeSites.delete(site);
    btn.classList.remove('is-active');
  } else {
    activeSites.add(site);
    btn.classList.add('is-active');
  }
});

function setStatus(text){
  statusReadout.textContent = text;
}

function setScanning(isScanning){
  scanline.classList.toggle('is-active', isScanning);
}

function siteLabel(key){
  const btn = siteToggle.querySelector(`.site-btn[data-site="${key}"]`);
  return btn ? btn.textContent : key;
}

function buildCard(item){
  const card = document.createElement('a');
  card.className = 'card';
  card.href = item.link || '#';
  card.target = '_blank';
  card.rel = 'noopener noreferrer';

  const img = document.createElement('img');
  img.className = 'card-thumb';
  img.loading = 'lazy';
  img.src = item.image || '';
  img.alt = item.title || 'listing image';
  img.onerror = () => { img.style.display = 'none'; };

  const title = document.createElement('div');
  title.className = 'card-title';
  title.textContent = item.title;

  const price = document.createElement('div');
  price.className = 'card-price';
  price.textContent = item.price;

  card.appendChild(img);
  card.appendChild(title);
  card.appendChild(price);
  return card;
}

function renderResults(data){
  resultsBySite.innerHTML = '';

  if (!data.results || data.results.length === 0){
    emptyState.hidden = false;
    if (data.debug) {
      const debugInfo = Object.values(data.debug).filter(d => d).map(d => {
        let msg = `Cards found: ${d.cards_found || 0}`;
        if (d.likely_blocked) msg += ' (likely blocked)';
        return msg;
      }).join(' | ');
      emptyState.querySelector('p').textContent = `No listings parsed. ${debugInfo}`;
    } else {
      emptyState.querySelector('p').textContent = 'No listings parsed. Site markup may have changed — check the selectors in app.py.';
    }
    exportRow.hidden = true;
    return;
  }
  emptyState.hidden = true;
  exportRow.hidden = false;

  const frag = document.createDocumentFragment();

  data.sites.forEach(siteKey => {
    const items = data.by_site[siteKey] || [];
    const group = document.createElement('div');
    group.className = 'site-group';

    const header = document.createElement('div');
    header.className = 'site-group-header';
    header.innerHTML = `<span>${siteLabel(siteKey)}</span><span class="site-group-count">${items.length} found</span>`;
    group.appendChild(header);

    if (data.errors && data.errors[siteKey]){
      const err = document.createElement('div');
      err.className = 'site-group-error';
      err.textContent = data.errors[siteKey];
      group.appendChild(err);
    } else if (items.length === 0 && data.debug && data.debug[siteKey]){
      const d = data.debug[siteKey];
      const hint = document.createElement('div');
      hint.className = 'site-group-error';
      let msg = `0 cards matched. Page loaded: "${d.page_title || 'unknown'}".`;
      if (d.likely_blocked) msg += ' This looks like a CAPTCHA/bot-check page, not real results.';
      if (d.saved_debug_file) msg += ` Full HTML saved to ${d.saved_debug_file} for inspection.`;
      hint.textContent = msg;
      group.appendChild(hint);
    }

    if (items.length){
      const grid = document.createElement('div');
      grid.className = 'results-grid';
      items.forEach(item => grid.appendChild(buildCard(item)));
      group.appendChild(grid);
    }

    frag.appendChild(group);
  });

  resultsBySite.appendChild(frag);
}

async function triggerExport(format){
  if (!lastResults.length) return;
  try {
    const res = await fetch(`/api/export/${format}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ results: lastResults }),
    });
    if (!res.ok){
      const data = await res.json().catch(() => ({}));
      throw new Error(data.error || 'Export failed.');
    }
    const blob = await res.blob();
    const disposition = res.headers.get('Content-Disposition') || '';
    const match = disposition.match(/filename=([^;]+)/);
    const ext = format === 'excel' ? 'xlsx' : format;
    const filename = match ? match[1].trim() : `hardware_results.${ext}`;

    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  } catch (err){
    setStatus('ERROR');
    errorState.hidden = false;
    errorState.textContent = err.message;
  }
}

exportCsvBtn.addEventListener('click', () => triggerExport('csv'));
exportExcelBtn.addEventListener('click', () => triggerExport('excel'));
exportJsonBtn.addEventListener('click', () => triggerExport('json'));

searchForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const query = queryInput.value.trim();
  if (!query || activeSites.size === 0) return;

  errorState.hidden = true;
  resultsBySite.innerHTML = '';
  emptyState.hidden = true;
  exportRow.hidden = true;
  setScanning(true);
  setStatus('SCANNING…');

  try {
    const params = new URLSearchParams({
      q: query,
      sites: [...activeSites].join(','),
      limit: limitSelect.value,
    });
    const res = await fetch(`/api/search?${params.toString()}`);
    const data = await res.json();

    if (!res.ok){
      throw new Error(data.error || 'Scan failed.');
    }

    lastResults = data.results || [];
    setStatus(`${data.count || 0} FOUND`);
    renderResults(data);
  } catch (err){
    setStatus('ERROR');
    errorState.hidden = false;
    errorState.textContent = err.message;
    emptyState.hidden = true;
  } finally {
    setScanning(false);
  }
});