async function jsonFetch(url, options = {}) {
  const response = await fetch(url, options);
  if (!response.ok) throw new Error(`${response.status} ${response.statusText}`);
  return response.json();
}

function formPayload(form) {
  return Object.fromEntries(new FormData(form).entries());
}

function findingSummary(item) {
  return item.findings.length ? item.findings.map(f => `${f.severity}: ${f.message}`).join('<br>') : '無';
}

async function loadRequirements() {
  const data = await jsonFetch('/api/requirements');
  document.querySelector('#requirements').innerHTML = `
    <article class="stat"><strong>90%+</strong><span>車牌辨識目標</span></article>
    <article class="stat"><strong>70%+</strong><span>車輛特徵/燈號查核目標</span></article>
    <article class="stat"><strong>2 小時內</strong><span>完成 8 小時影像初步稽核</span></article>
    <article class="stat"><strong>1 年以上</strong><span>報表保存與歷史查詢</span></article>
    <article class="panel"><h2>功能需求</h2><ul>${data.functional_requirements.map(x => `<li>${x}</li>`).join('')}</ul></article>
    <article class="panel"><h2>非功能/資安需求</h2><ul>${data.non_functional_requirements.map(x => `<li>${x}</li>`).join('')}</ul></article>`;
}

async function loadReports() {
  const data = await jsonFetch('/api/reports?limit=50');
  document.querySelector('#reportsBody').innerHTML = data.items.map(item => `
    <tr><td>${item.id}</td><td>${item.record.plate}</td><td>${item.status}</td><td>${item.score}</td><td>${findingSummary(item)}</td><td>${item.created_at || item.processed_at}</td></tr>`).join('') || '<tr><td colspan="6">尚無報表</td></tr>';
}

document.querySelector('#auditForm').addEventListener('submit', async (event) => {
  event.preventDefault();
  const result = await jsonFetch('/api/audit', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(formPayload(event.currentTarget))
  });
  document.querySelector('#result').textContent = JSON.stringify(result, null, 2);
  await loadReports();
});

document.querySelector('#csvButton').addEventListener('click', async () => {
  const result = await jsonFetch('/api/audit/csv', { method: 'POST', body: document.querySelector('#csvInput').value });
  document.querySelector('#result').textContent = JSON.stringify(result, null, 2);
  await loadReports();
});

document.querySelector('#refreshButton').addEventListener('click', loadReports);
loadRequirements().then(loadReports).catch(error => { document.querySelector('#result').textContent = error.stack; });
