import os
import json
import tempfile
from flask import Blueprint, render_template, request, send_file, current_app, jsonify
from .utils import render_resume_pdf, generate_portfolio_zip, save_profile

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Home page with CTA and sample previews."""
    return render_template('home.html')


@main_bp.route('/create', methods=['GET'])
def create():
    """Form page for user to input profile info and preview."""
    return render_template('create.html')


@main_bp.route('/preview/resume', methods=['POST'])
def preview_resume():
    """Return rendered HTML for client-side preview."""
    data = request.get_json() or {}
    tpl = data.get('template', 'classic')
    allowed = {'classic','modern','minimal'}
    if tpl not in allowed:
        tpl = 'classic'
    html = render_template(f'resume_templates/{tpl}.html', data=data)
    return jsonify({'html': html})


@main_bp.route('/generate/resume', methods=['POST'])
def generate_resume():
    """Generate a PDF resume from submitted data and return the file."""
    # Accept JSON or form-encoded data
    data = request.get_json() or request.form.to_dict()

    tpl = data.get('template', 'classic')
    allowed = {'classic','modern','minimal'}
    if tpl not in allowed:
        tpl = 'classic'

    # Render HTML using the selected Jinja template
    html = render_template(f'resume_templates/{tpl}.html', data=data)

    # Convert HTML to PDF
    pdf_path = render_resume_pdf(html)
    return send_file(pdf_path, as_attachment=True, download_name=f'resume_{tpl}.pdf')


@main_bp.route('/generate/portfolio', methods=['POST'])
def generate_portfolio():
    """Generate a static portfolio site and return as a ZIP file."""
    data = request.get_json() or request.form.to_dict()
    zip_path = generate_portfolio_zip(data)
    return send_file(zip_path, as_attachment=True, download_name='portfolio.zip')


@main_bp.route('/sample')
def sample():
    """Render a sample resume from sample_data."""
    sample_path = os.path.join(os.path.dirname(__file__), '..', 'sample_data', 'sample_user.json')
    with open(sample_path) as f:
        data = json.load(f)
    return render_template('resume_templates/classic.html', data=data)
