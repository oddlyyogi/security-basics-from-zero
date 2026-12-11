import ssl
from pathlib import Path

def test_hybrid_only_config_names_the_hybrid_group():
    text = Path("pki/pq-only.cnf").read_text()
    assert "Groups = X25519MLKEM768" in text

def test_python_links_an_openssl_with_ml_kem():
    assert ssl.OPENSSL_VERSION_INFO >= (3, 5)
