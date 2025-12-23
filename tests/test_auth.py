import hashlib


def generate_hash(p):
    return hashlib.sha256(p.encode()).hexdigest()


def check_hash(h, p):
    return h == hashlib.sha256(p.encode()).hexdigest()


def test_password_hashing_fallback():
    h = generate_hash('secret123')
    assert check_hash(h, 'secret123') is True
    assert not check_hash(h, 'wrong')
