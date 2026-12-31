"""Vazir PROFILES v3: har naam ki apni local yaad aur settings.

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


def update(naam, field, value):
    """Maujood profile ka field badlein; name aur version pehchan ke liye mehfooz hain.

    Memory aur settings dictionaries hain, tags saaf strings ki list hai.
    Pasand ya doosra JSON field bhi rakh sakte hain; active user nahin badalta.
    """
    with _lock:
        naam = _name(naam)
        if not isinstance(field, str) or not field.strip():
            raise ValueError('field khaali nahin ho sakta')
        field = field.strip()
        if field in ('name', 'version'):
            raise ValueError('pehchan ka field nahin badal sakte')
        if field in ('memory', 'settings') and not isinstance(value, dict):
            raise TypeError(field + ' dictionary hona chahiye')
        if field == 'tags':
            if not isinstance(value, type([])):
                raise TypeError('tags list honi chahiye')
            value = sorted({_name(tag) for tag in value})
        path = profile_path(naam)
        data = _read(path, naam)
        data[field] = copy.deepcopy(value)
        _write(path, data)
        return copy.deepcopy(data)


def _profiles():
    """Isi folder ki profiles parhein; kharab file ki ghalati saamne laayein."""
    for path in sorted(_root().glob('*.json')):
        naam = bytes.fromhex(path.stem).decode('utf-8')
        yield _read(path, _name(naam))


def list():
    """Sab profiles ke naam tarteeb se dein; koi user select na karein."""
    with _lock:
        return sorted(data['name'] for data in _profiles())


def add_tag(naam, tag):
    """Profile par aik saaf tag lagayein; dobara wohi tag na jorein."""
    with _lock:
        naam = _name(naam)
        data = _read(profile_path(naam), naam)
        return update(naam, 'tags', data.get('tags', []) + [_name(tag)])


def find_by_tag(tag):
    """Poore tag se naam dhoondein; bare chhote huroof aik samjhein."""
    tag = _name(tag).casefold()
    with _lock:
        return sorted(data['name'] for data in _profiles()
                      if any(t.casefold() == tag for t in data.get('tags', [])))


def search(query):
    """Naam ya pasand mein lafz dhoond kar naam dein; khaali sawal sab deta hai.

    Pasand top-level pasand/preferences aur memory/settings mein dhoondi jati hai.
    Bare chhote huroof ka farq nahin; active user aur files nahin badalte.
    """
    if not isinstance(query, str):
        raise TypeError('query string honi chahiye')
    query = query.strip().casefold()
    with _lock:
        return sorted(data['name'] for data in _profiles()
                      if query in (data['name'] + ' ' + json.dumps(
                          [data.get('pasand', ''), data.get('preferences', ''),
                           data['memory'], data['settings']], ensure_ascii=False)).casefold())


def diff(left, right):
    """Do maujood profiles ke field farq dein; pehchan name ko nazarandaaz karein.

    Har farq mein path ki list, kind aur maujood before/after naqal hoti hai.
    Dictionaries andar tak, lists aik poora field samjhi jati hain.
    Koi file ya active user nahin badalta.
    """
    with _lock:
        a = _read(profile_path(left), _name(left))
        b = _read(profile_path(right), _name(right))
        changes = []
        def walk(x, y, path):
            """Har badle hue patte tak saaf rasta banayein."""
            if isinstance(x, dict) and isinstance(y, dict):
                for key in sorted(x.keys() | y.keys()):
                    if not path and key == 'name':
                        continue
                    here = path + [key]
                    if key not in x:
                        changes.append({'path': here, 'kind': 'added', 'after': copy.deepcopy(y[key])})
                    elif key not in y:
                        changes.append({'path': here, 'kind': 'removed', 'before': copy.deepcopy(x[key])})
                    else:
                        walk(x[key], y[key], here)
            elif type(x) is not type(y) or x != y:
                changes.append({'path': path, 'kind': 'changed',
                                'before': copy.deepcopy(x), 'after': copy.deepcopy(y)})
        walk(a, b, [])
        return changes


def merge(left, right, target, *, overwrite=False):
    """Do profiles ko target mein jorein; active user na badlein.

    Dictionaries andar tak jurti hain; takraar par right jeetta hai.
    Top-level tags ka saaf majmua banta hai; baqi lists right ki hoti hain.
    Maujood target sirf overwrite=True se badlega; source khud nahin badalte.
    """
    with _lock:
        a = _read(profile_path(left), _name(left))
        b = _read(profile_path(right), _name(right))
        def combine(x, y):
            """Dictionaries jorein aur doosri qeemat ki alag naqal lein."""
            result = copy.deepcopy(x)
            for key, value in y.items():
                if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                    result[key] = combine(result[key], value)
                else:
                    result[key] = copy.deepcopy(value)
            return result
        data = combine(a, b)
        data['name'] = _name(target)
        if 'tags' in a or 'tags' in b:
            data['tags'] = sorted({_name(tag) for tag in a.get('tags', []) + b.get('tags', [])})
        return import_json(json.dumps(data, ensure_ascii=False, allow_nan=False), overwrite=overwrite)


def export_json(naam):
    """Profile ka mukammal JSON matn dein; file aur active user na badlein.

    Yeh plain text hai; baantne se pehle zaati maloomat khud jaanchein.
    """
    with _lock:
        data = _read(profile_path(naam), _name(naam))
        return json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n'


def import_json(text, *, naam=None, overwrite=False):
    """JSON matn se profile bachayein; naam dein to nayi pehchan dein.

    Version 1 ka dhacha lazmi hai; izafi fields bachti hain aur tags saaf hote hain.
    Maujood file par overwrite=True lazmi hai; ghalati par file aur active user bachain.
    """
    if not isinstance(text, str):
        raise TypeError('JSON matn string hona chahiye')
    def invalid(value):
        """NaN aur Infinity jaise ghair JSON adad rokein."""
        raise ValueError('ghair JSON adad: ' + value)
    data = json.loads(text, parse_constant=invalid)
    if (not isinstance(data, dict) or type(data.get('version')) is not int
            or data['version'] != 1 or not isinstance(data.get('memory'), dict)
            or not isinstance(data.get('settings'), dict)):
        raise ValueError('profile ka dhacha ghalat hai')
    original = _name(data.get('name'))
    data['name'] = original if naam is None else _name(naam)
    if 'tags' in data:
        if not isinstance(data['tags'], type([])):
            raise TypeError('tags list honi chahiye')
        data['tags'] = sorted({_name(tag) for tag in data['tags']})
    with _lock:
        path = profile_path(data['name'])
        if path.exists() and not overwrite:
            raise FileExistsError('profile pehle se maujood hai')
        _write(path, data)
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
        
