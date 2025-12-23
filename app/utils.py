import os
import json
import tempfile
import zipfile
from jinja2 import Template

try:
    from weasyprint import HTML
    WEASYPRINT_AVAILABLE = True
except Exception:
    WEASYPRINT_AVAILABLE = False


def render_resume_pdf(html_content: str) -> str:
    """Render HTML content to a PDF file and return the path.

    Uses WeasyPrint if available. Returns path to temporary PDF file.
    """
    fd, out_path = tempfile.mkstemp(suffix='.pdf')
    os.close(fd)

    if WEASYPRINT_AVAILABLE:
        HTML(string=html_content).write_pdf(out_path)
    else:
        # Fallback: save HTML and inform user to convert manually
        html_path = out_path.replace('.pdf', '.html')
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        # create a tiny PDF placeholder so the route can return a file
        with open(out_path, 'wb') as f:
            f.write(b'%PDF-1.4\n%Fallback: convert the corresponding HTML to PDF using wkhtmltopdf or WeasyPrint.')

    return out_path


def generate_portfolio_zip(data: dict) -> str:
    """Create a small static site with one page from the given data and zip it."""
    tmpdir = tempfile.mkdtemp()
    site_dir = os.path.join(tmpdir, 'site')
    os.makedirs(site_dir, exist_ok=True)

    # Basic index.html rendered from a simple template
    template_path = os.path.join(os.path.dirname(__file__), 'templates', '..', 'templates', 'portfolio_template.html')
    # The above path is relative; for safety, use Jinja via simple Template
    from pathlib import Path
    tpl = Path(__file__).parent / 'templates' / '..' / 'templates' / 'portfolio_template.html'
    if tpl.exists():
        tpl_text = tpl.read_text(encoding='utf-8')
    else:
        tpl_text = "<html><body><h1>{{ data.get('name', 'My Portfolio') }}</h1></body></html>"

    html = Template(tpl_text).render(data=data)
    index_path = os.path.join(site_dir, 'index.html')
    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(html)

    # copy CSS and JS (minimal inline for now)
    css_dir = os.path.join(site_dir, 'assets')
    os.makedirs(css_dir, exist_ok=True)
    with open(os.path.join(css_dir, 'style.css'), 'w') as f:
        f.write('body { font-family: Arial, sans-serif; padding:20px; max-width:900px; margin:auto;}')

    # Create ZIP
    fd, zip_path = tempfile.mkstemp(suffix='.zip')
    os.close(fd)
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(site_dir):
            for file in files:
                full = os.path.join(root, file)
                arcname = os.path.relpath(full, site_dir)
                z.write(full, arcname=arcname)

    return zip_path


def save_profile(data: dict, filename: str = None):
    """Save profile data as JSON in a simple data directory."""
    base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    data_dir = os.path.join(base, 'data')
    os.makedirs(data_dir, exist_ok=True)
    name = filename or data.get('email', 'profile')
    safe_name = name.replace('@', '_at_')
    path = os.path.join(data_dir, f'{safe_name}.json')
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    return path
