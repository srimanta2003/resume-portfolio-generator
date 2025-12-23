document.addEventListener('DOMContentLoaded', () => {
  const fields = ['name','email','phone','location','college','degree','year','skills','project_title','project_desc'];
  fields.forEach(id => {
    const el = document.getElementById(id);
    if (!el) return;
    el.addEventListener('input', updatePreview);
  });

  // Listen for template changes
  document.querySelectorAll('input[name="template"]').forEach(r => r.addEventListener('change', updatePreview));

  document.getElementById('download-resume').addEventListener('click', () => {
    const data = gatherForm();

    fetch('/generate/resume', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    }).then(r => r.blob()).then(blob => {
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url; a.download = 'resume.pdf'; a.click();
      URL.revokeObjectURL(url);
    }).catch(err => alert('Error generating resume: ' + err));
  });

  document.getElementById('download-portfolio').addEventListener('click', () => {
    const data = gatherForm();
    fetch('/generate/portfolio', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data)
    }).then(r => r.blob()).then(blob => {
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url; a.download = 'portfolio.zip'; a.click();
      URL.revokeObjectURL(url);
    }).catch(err => alert('Error generating portfolio: ' + err));
  });

  // Save profile button (stores to DB if logged in)
  document.getElementById('save-profile').addEventListener('click', () => {
    const data = gatherForm();
    fetch('/save_profile', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })
      .then(r => r.json()).then(js => alert('Profile saved'))
      .catch(err => alert('Error saving profile: ' + err));
  });

  // AI generate summary
  document.getElementById('gen-summary').addEventListener('click', () => {
    const data = gatherForm();
    fetch('/ai/summary', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(data) })
      .then(r => r.json()).then(js => {
        const about = document.getElementById('about');
        if (about) about.value = js.summary;
        else alert(js.summary);
      }).catch(err => alert('AI error: ' + err));
  });

  function gatherForm(){
    const d = {};
    fields.forEach(id => { const el = document.getElementById(id); d[id] = el ? el.value : ''; });
    const tpl = document.querySelector('input[name="template"]:checked');
    d['template'] = tpl ? tpl.value : 'classic';
    return d;
  }

  function updatePreview(){
    // Server-rendered preview for accuracy
    const data = gatherForm();
    fetch('/preview/resume', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data)
    }).then(r => r.json()).then(js => {
      document.getElementById('preview-area').innerHTML = js.html;
    }).catch(err => {
      // fallback minimal client update
      document.getElementById('p-name').textContent = document.getElementById('name').value || 'Your Name';
      document.getElementById('p-contact').textContent = [document.getElementById('email').value, document.getElementById('phone').value, document.getElementById('location').value].filter(Boolean).join(' • ');
      document.getElementById('p-education').textContent = [document.getElementById('college').value, document.getElementById('degree').value, document.getElementById('year').value].filter(Boolean).join(' — ');
      document.getElementById('p-skills').textContent = document.getElementById('skills').value || '—';
      document.getElementById('p-project').textContent = (document.getElementById('project_title').value ? document.getElementById('project_title').value + ' — ' : '') + (document.getElementById('project_desc').value || 'short description');
    });
  }

  // initial preview
  updatePreview();

});