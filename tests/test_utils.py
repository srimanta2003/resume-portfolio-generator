import os
import zipfile
import importlib.util

# Load utils module directly without importing the app package (avoids Flask dependency in test env)
spec = importlib.util.spec_from_file_location('utils', os.path.join(os.path.dirname(__file__), '..', 'app', 'utils.py'))
utils = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utils)

def test_generate_portfolio_zip_creates_zip(tmp_path):
    data = {'name': 'Test User', 'project_title': 'Test Project', 'project_desc': 'Desc', 'skills': 'Py,JS'}
    zip_path = utils.generate_portfolio_zip(data)
    assert os.path.exists(zip_path)
    # ensure ZIP contains index.html and assets/style.css
    with zipfile.ZipFile(zip_path, 'r') as z:
        namelist = z.namelist()
        assert 'index.html' in namelist
        assert any('assets/style.css' in n for n in namelist)


def test_save_profile_writes_file(tmp_path, monkeypatch):
    # ensure the utils module uses a data directory we can control
    # monkeypatch the __file__ location so save_profile writes to tests/tmp dir
    monkeypatch.setattr(utils, '__file__', os.path.join(os.path.dirname(__file__), '..', 'app', '__init__.py'))

    data = {'email': 'tester@example.com', 'name': 'Tester'}
    path = utils.save_profile(data)
    assert os.path.exists(path)
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
        assert 'tester@example.com' in content
    # cleanup
    os.remove(path)
