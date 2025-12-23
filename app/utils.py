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
    """Create a small static site with one page from the given data and zip it.

    This function tries to use Flask's `render_template` when running inside the app
    context, but will fall back to a minimal static HTML if Flask is not available
    (useful for tests or environments without Flask installed).
    """
    try:
        from flask import render_template
    except Exception:
        render_template = None

    tmpdir = tempfile.mkdtemp()
    site_dir = os.path.join(tmpdir, 'site')
    os.makedirs(site_dir, exist_ok=True)

    # Use Flask's render_template to render the portfolio template for consistent output
    if render_template:
        try:
            html = render_template('portfolio_template.html', data=data)
        except Exception:
            html = f"<html><body><h1>{data.get('name','My Portfolio')}</h1></body></html>"
    else:
        html = f"<html><body><h1>{data.get('name','My Portfolio')}</h1></body></html>"

    index_path = os.path.join(site_dir, 'index.html')
    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(html)

    # copy CSS from the app static folder so the exported site looks similar
    css_dir = os.path.join(site_dir, 'assets')
    os.makedirs(css_dir, exist_ok=True)
    try:
        src_css = os.path.join(os.path.dirname(__file__), '..', 'static', 'css', 'style.css')
        with open(src_css, 'r', encoding='utf-8') as sf, open(os.path.join(css_dir, 'style.css'), 'w', encoding='utf-8') as tf:
            tf.write(sf.read())
    except Exception:
        with open(os.path.join(css_dir, 'style.css'), 'w', encoding='utf-8') as f:
            f.write('body{font-family:Arial;padding:20px;}')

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
