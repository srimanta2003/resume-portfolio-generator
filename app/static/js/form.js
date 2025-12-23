document.addEventListener('DOMContentLoaded', () => {
  const fields = ['name','email','phone','location','college','degree','year','skills','project_title','project_desc'];
  fields.forEach(id => {
    const el = document.getElementById(id);
    if (!el) return;
    el.addEventListener('input', updatePreview);
  });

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

  function gatherForm(){
    const d = {};
    fields.forEach(id => { const el = document.getElementById(id); d[id] = el ? el.value : ''; });
    return d;
  }

  function updatePreview(){
    document.getElementById('p-name').textContent = document.getElementById('name').value || 'Your Name';
    document.getElementById('p-contact').textContent = [document.getElementById('email').value, document.getElementById('phone').value, document.getElementById('location').value].filter(Boolean).join(' • ');
    document.getElementById('p-education').textContent = [document.getElementById('college').value, document.getElementById('degree').value, document.getElementById('year').value].filter(Boolean).join(' — ');
    document.getElementById('p-skills').textContent = document.getElementById('skills').value || '—';
    document.getElementById('p-project').textContent = (document.getElementById('project_title').value ? document.getElementById('project_title').value + ' — ' : '') + (document.getElementById('project_desc').value || 'short description');
  }

});