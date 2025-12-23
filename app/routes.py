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


@main_bp.route('/save_profile', methods=['POST'])
def save_profile_route():
    """Save profile to DB (if logged in) or to disk.

    Returns JSON success and saved path/info.
    """
    from flask import jsonify
    from .utils import save_profile as save_profile_file
    data = request.get_json() or request.form.to_dict()

    # If user is authenticated, save to DB
    try:
        from flask_login import current_user
        from .models import Profile
        if current_user and current_user.is_authenticated:
            p = Profile(name=data.get('name'), email=data.get('email'), data=json.dumps(data), user_id=current_user.id)
            from . import db
            db.session.add(p)
            db.session.commit()
            return jsonify({'status': 'ok', 'id': p.id})
    except Exception:
        pass

    # fallback: save to disk
    path = save_profile_file(data)
    return jsonify({'status': 'ok', 'path': path})


@main_bp.route('/dashboard')
def dashboard():
    from flask_login import current_user, login_required
    from .models import Profile
    # require login to see dashboard
    if not current_user or not current_user.is_authenticated:
        from flask import redirect
        return redirect(url_for('auth.login'))
    profiles = Profile.query.filter_by(user_id=current_user.id).order_by(Profile.created_at.desc()).all()
    return render_template('dashboard.html', profiles=profiles)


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


@main_bp.route('/ai/summary', methods=['POST'])
def ai_summary():
    data = request.get_json() or {}
    from .ai_utils import resume_summary
    text = data.get('text') or ' '.join([data.get('about',''), data.get('project_desc','')])
    return jsonify({'summary': resume_summary(text)})


@main_bp.route('/ai/skills', methods=['POST'])
def ai_skills():
    data = request.get_json() or {}
    from .ai_utils import skill_suggestions
    skills = data.get('skills','')
    return jsonify({'skills': skill_suggestions(skills)})


@main_bp.route('/sample')
def sample():
    """Render a sample resume from sample_data."""
    sample_path = os.path.join(os.path.dirname(__file__), '..', 'sample_data', 'sample_user.json')
    with open(sample_path) as f:
        data = json.load(f)
    return render_template('resume_templates/classic.html', data=data)
