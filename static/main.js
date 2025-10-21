// --------- Charts (Chart.js) ----------
window.renderGenresBar = (canvasId, data) => {
  const labels = data.map(d => d.genre);
  const counts = data.map(d => d.count);
  new Chart(document.getElementById(canvasId), {
    type: 'bar',
    data: {
      labels,
      datasets: [{ label: 'Count', data: counts }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: true }},
      scales: { x: { ticks: { autoSkip: false } } }
    }
  });
};

window.renderAvgRatingLine = (canvasId, data) => {
  const labels = data.map(d => d.year);
  const vals   = data.map(d => d.avg_rating);
  new Chart(document.getElementById(canvasId), {
    type: 'line',
    data: {
      labels,
      datasets: [{ label: 'Avg IMDb Rating', data: vals, tension: 0.2 }]
    },
    options: { responsive: true }
  });
};

// --------- CRUD (fetch API) ----------
window.initCRUD = () => {
  const formCreate = document.getElementById('formCreate');
  if (formCreate) {
    formCreate.addEventListener('submit', async (e) => {
      e.preventDefault();
      const fd = new FormData(formCreate);
      const payload = {
        title: fd.get('title'),
        year: fd.get('year'),
        genres: (fd.get('genres') || '').split(',').map(s => s.trim()).filter(Boolean),
        rating: fd.get('rating'),
        votes: fd.get('votes')
      };
      const r = await fetch('/api/movies', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (r.ok) location.reload();
      else alert('Thêm thất bại');
    });
  }

  const tbody = document.getElementById('tblBody');
  if (!tbody) return;

  tbody.addEventListener('click', async (e) => {
    const tr = e.target.closest('tr');
    if (!tr) return;
    const id = tr.dataset.id;

    if (e.target.classList.contains('btn-save')) {
      const inputs = tr.querySelectorAll('input[data-field]');
      const data = {};
      inputs.forEach(inp => {
        const key = inp.dataset.field;
        let val = inp.value;
        if (key === 'genres') {
          val = val.split(',').map(s => s.trim()).filter(Boolean);
        }
        data[key] = val;
      });
      const r = await fetch(`/api/movies/${id}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
      });
      if (r.ok) alert('Cập nhật thành công');
      else alert('Cập nhật thất bại');
    }

    if (e.target.classList.contains('btn-del')) {
      if (!confirm('Bạn chắc chắn muốn xoá?')) return;
      const r = await fetch(`/api/movies/${id}`, { method: 'DELETE' });
      if (r.ok) tr.remove();
      else alert('Xoá thất bại');
    }
  });
};
