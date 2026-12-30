"""VAULT v1: password se band local raaz; sirf Python stdlib.

save(naam, secret, password), read(naam, password), list() istemal karein.
VAZIR_VAULT_DIR se jagah chunein; default ~/.vazir/vault hai.
Naam 1-64 ASCII haroof, adad, underscore ya dash hon; naam private nahin.
Secret UTF-8 str hai (zyada se zyada 1 MiB); password khaali na ho.

PBKDF2-HMAC-SHA256 (600000 daur, random 16-byte salt) se alag encryption
ke aur MAC ke keys banti hain. Random 16-byte nonce aur HMAC counter stream
ke saath XOR hota hai; HMAC-SHA256 naam, header aur ciphertext ko baandhta
hai. Base64 ko encryption nahin samjha gaya. MAC milne se pehle decrypt nahin.
Disk aur temporary file mein kabhi plaintext secret ya password nahin likhte.

Yeh chhota stdlib-only v1 hai, audited password manager ka badal nahin.
Mazboot password aur OS account ki hifazat zaroori hai. RAM, swap, backups,
file naam aur size chhupane ka daawa nahin; local hostile process sandbox nahin.
CLI sirf --test deta hai taake secret argv ya shell history mein na aaye.
"""
import argparse
import hashlib
import hmac
import os
from pathlib import Path
import re
import secrets
import tempfile

MAGIC = b"VZV1"
ROUNDS = 600000
MAX_SECRET = 1024 * 1024
_NAME = re.compile(r"[A-Za-z0-9_-]{1,64}")


def _name(naam):
    """Naam ko file path banne se pehle sakhti se jaancho."""
    if not isinstance(naam, str) or _NAME.fullmatch(naam) is None:
        raise ValueError("Naam 1-64 ASCII haroof, adad, underscore ya dash ho")
    return naam


def _root(create=False):
    """Vault ki alag directory lo; POSIX par sirf owner ko ijazat do."""
    root = Path(os.environ.get("VAZIR_VAULT_DIR", str(Path.home() / ".vazir" / "vault"))).expanduser()
    if root.is_symlink():
        raise ValueError("Vault directory symlink nahin ho sakti")
    if create:
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
        if os.name == "posix":
            root.chmod(0o700)
    return root


def _keys(password, salt):
    """Password se do alag keys nikalo; password kabhi save na karo."""
    if not isinstance(password, str) or not password:
        raise ValueError("Password ghair-khaali str ho")
    material = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ROUNDS, dklen=64)
    return material[:32], material[32:]


def _xor(data, key, nonce):
    """Har block ke liye domain-alag HMAC stream se XOR karo."""
    output = bytearray()
    for offset in range(0, len(data), 32):
        counter = (offset // 32).to_bytes(8, "big")
        stream = hmac.digest(key, b"VAULT-v1-stream\0" + nonce + counter, "sha256")
        output.extend(a ^ b for a, b in zip(data[offset:offset + 32], stream))
    return bytes(output)


def _tag(key, naam, payload):
    """Naam aur poore encrypted payload ka tamper tag nikalo."""
    return hmac.digest(key, b"VAULT-v1-tag\0" + naam.encode("ascii") + b"\0" + payload, "sha256")


def save(naam, secret, password):
    """Raaz encrypt karke atomic file likho; purana naam ho to badal do.

    File ka Path lautata hai; plaintext kabhi disk par nahin jaata.
    """
    naam = _name(naam)
    if not isinstance(secret, str):
        raise TypeError("Secret str ho")
    plain = secret.encode("utf-8")
    if len(plain) > MAX_SECRET:
        raise ValueError("Secret 1 MiB se bara nahin ho sakta")
    salt, nonce = secrets.token_bytes(16), secrets.token_bytes(16)
    enc, mac = _keys(password, salt)
    payload = MAGIC + salt + nonce + _xor(plain, enc, nonce)
    sealed = payload + _tag(mac, naam, payload)
    root = _root(create=True)
    target = root / (naam + ".vault")
    fd, temporary = tempfile.mkstemp(prefix=".vault-", dir=root)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(sealed)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return target


def read(naam, password):
    """Sahi password aur saalim tag par hi raaz lautao; warna ValueError.

    Ghair-mojood naam par FileNotFoundError milta hai. Symlink na kholo.
    """
    naam = _name(naam)
    path = _root() / (naam + ".vault")
    if path.is_symlink():
        raise ValueError("Vault entry symlink nahin ho sakti")
    with path.open("rb") as handle:
        sealed = handle.read(MAX_SECRET + 69)
    if not 68 <= len(sealed) <= MAX_SECRET + 68 or sealed[:4] != MAGIC:
        raise ValueError("Password ghalat ya vault file kharab hai")
    payload, supplied = sealed[:-32], sealed[-32:]
    enc, mac = _keys(password, payload[4:20])
    if not hmac.compare_digest(supplied, _tag(mac, naam, payload)):
        raise ValueError("Password ghalat ya vault file kharab hai")
    return _xor(payload[36:], enc, payload[20:36]).decode("utf-8")


def list():
    """Sirf saaf naam sort karke do; raaz ya password kabhi na kholo."""
    root = _root()
    if not root.exists():
        return []
    return sorted(p.stem for p in root.glob("*.vault")
                  if not p.is_symlink() and p.is_file() and _NAME.fullmatch(p.stem))


def selftest():
    """Temporary vault mein sahi, ghalat aur badli file ke imtehan lo."""
    from unittest.mock import patch

    def rejected(call, error=ValueError):
        """Ghalat darkhwast ka band rehna lazmi samjho."""
        try:
            call()
        except error:
            return
        raise AssertionError("Ghalat darkhwast qabool hui")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "private"
        with patch.dict(os.environ, {"VAZIR_VAULT_DIR": str(root)}):
            assert list() == [] and not root.exists()
            secret, password = "nihayat-private-SECRET-123 Urdu: raaz \u2603", "test-only-password"
            path = save("alpha", secret, password)
            original = path.read_bytes()
            assert read("alpha", password) == secret
            assert secret.encode() not in original and password.encode() not in original
            rejected(lambda: read("alpha", "wrong-password"))
            assert path.read_bytes() == original
            save("alpha", secret, password)
            assert path.read_bytes() != original
            assert read("alpha", password) == secret
            save("empty", "", password)
            assert read("empty", password) == ""
            assert list() == ["alpha", "empty"]
            path.write_bytes(original[:-1] + bytes([original[-1] ^ 1]))
            rejected(lambda: read("alpha", password))
            path.write_bytes(original[:10])
            rejected(lambda: read("alpha", password))
            path.write_bytes(original)
            (root / "renamed.vault").write_bytes(original)
            rejected(lambda: read("renamed", password))
            rejected(lambda: read("missing", password), FileNotFoundError)
            for bad in ("../escape", "", "/absolute", "a/b", "a.b", "x" * 65):
                rejected(lambda: save(bad, secret, password))
                rejected(lambda: read(bad, password))
            rejected(lambda: save("bad", secret, ""))
            rejected(lambda: save("bad", b"bytes", password), TypeError)
            rejected(lambda: save("bad", "x" * (MAX_SECRET + 1), password))
            save("alpha", "naya-raaz", "naya-password")
            assert read("alpha", "naya-password") == "naya-raaz"
            rejected(lambda: read("alpha", password))
            assert not tuple(root.glob(".vault-*"))
            assert not (root / "bad.vault").exists()
            if os.name == "posix":
                assert root.stat().st_mode & 0o777 == 0o700
                assert path.stat().st_mode & 0o777 == 0o600
    print("VAULT v1 selftests PASS (sahi/ghalat password, tamper, persistence, atomic file)")


def main():
    """Sirf offline selftest chalao; asal raaz CLI par na maango."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.test:
        selftest()
    else:
        parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
