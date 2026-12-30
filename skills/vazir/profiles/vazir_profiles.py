"""Vazir PROFILES v1: har naam ki apni local yaad aur settings.

switch_user(naam) profile kholta hai; current_user() naam ya None deta hai.
get_profile() ki naqal badal kar save_profile(memory=..., settings=...) karein.
VAZIR_PROFILES_DIR se data ki jagah chunein; default isi folder ka data/ hai.
JSON plain text hai, raaz rakhne ki tijori nahin. Aik waqt mein aik writer rakhein.
Naam case-sensitive hain aur bahar ki khaali jagah hata di jati hai.
"""
import argparse
import copy
import json
import os
from pathlib import Path
import tempfile
import threading

_active = None
_lock = threading.RLock()


def _root():
    """Maujooda data folder ka rasta dein, import par kuch na likhein."""
    return Path(os.environ.get('VAZIR_PROFILES_DIR', str(Path(__file__).parent / 'data'))).resolve()


def _name(naam):
    """Saaf aur mehdood naam lein taa ke file ka naam mehfooz rahe."""
    if not isinstance(naam, str) or not naam.strip():
        raise ValueError('naam khaali nahin ho sakta')
    naam = naam.strip()
    if len(naam.encode('utf-8')) > 100:
        raise ValueError('naam 100 UTF-8 bytes se lamba hai')
    return naam


def profile_path(naam):
    """Naam ka mustaqil rasta dein; slash bhi folder se bahar nahin jata."""
    return _root() / ( _name(naam).encode('utf-8').hex() + '.json')


def _read(path, naam):
    """Sahi JSON parhein; kharab file ko kabhi khamoshi se na mitayein."""
    data = json.loads(path.read_text(encoding='utf-8'))
    if (not isinstance(data, dict) or data.get('version') != 1
            or data.get('name') != naam or not isinstance(data.get('memory'), dict)
            or not isinstance(data.get('settings'), dict)):
        raise ValueError('profile ka dhacha ghalat hai')
    return data


def _write(path, data):
    """Pehle JSON tayyar karein phir aik hi qadam mein file badlein."""
    text = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent,
                                         prefix='.profile-', delete=False) as handle:
            temp = Path(handle.name)
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
    finally:
        if temp is not None and temp.exists():
            temp.unlink()


def switch_user(naam):
    """Naya naam ho to banayein, purana ho to usi file ko kholein."""
    global _active
    with _lock:
        naam = _name(naam)
        path = profile_path(naam)
        if path.exists():
            data = _read(path, naam)
        else:
            data = {'version': 1, 'name': naam, 'memory': {}, 'settings': {}}
            _write(path, data)
        _active = (naam, path)
        return copy.deepcopy(data)


def current_user():
    """Chuna hua naam dein; pehle intikhab se pehle None milega."""
    with _lock:
        return None if _active is None else _active[0]


def get_profile():
    """Maujooda user ki file se taza aur alag naqal dein."""
    with _lock:
        if _active is None:
            raise RuntimeError('pehle switch_user karein')
        naam, path = _active
        return _read(path, naam)


def save_profile(*, memory=None, settings=None):
    """Di hui dictionaries bachayein; na diya hissa pehle jaisa rakhein."""
    with _lock:
        data = get_profile()
        for key, value in (('memory', memory), ('settings', settings)):
            if value is not None:
                if not isinstance(value, dict):
                    raise TypeError(key + ' dictionary hona chahiye')
                data[key] = copy.deepcopy(value)
        _write(_active[1], data)
        return copy.deepcopy(data)


def selftest():
    """Alag aarzi folder mein poori profiles jaanch chalayein."""
    from selftest_profiles import run_tests
    run_tests()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
    else:
        parser.print_help()
