"""Vazir UNDO v1: offline JSON aur text ki LIFO hifazati naqal.

snapshot(naam) mein naam file ka path hai. Kamyab undo snapshot hata deta
hai. Ek waqt mein aik writer chalayein; snapshots ko trusted rakhein.
"""
import shutil
import json
import os

SNAPSHOTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'snapshots')


def _inside(path, root):
    """Bataye ke path hifazati folder ke andar hai ya nahin."""
    return os.path.commonpath([os.path.realpath(path), os.path.realpath(root)]) == os.path.realpath(root)


def _entries():
    """Mukammal snapshots purane se naye tak parhein."""
    if not os.path.exists(SNAPSHOTS_DIR):
        return []
    result = []
    for name in sorted(os.listdir(SNAPSHOTS_DIR)):
        folder = os.path.join(SNAPSHOTS_DIR, name)
        if len(name) != 12 or not name.isdigit() or not os.path.isdir(folder):
            continue
        if os.path.islink(folder):
            raise ValueError('Snapshot folder symlink nahin ho sakta')
        with open(os.path.join(folder, 'meta.json'), encoding='utf-8') as handle:
            meta = json.load(handle)
        target = meta.get('path')
        if not isinstance(target, str) or not os.path.isabs(target) or _inside(target, SNAPSHOTS_DIR):
            raise ValueError('Snapshot ka target durust nahin')
        if os.path.islink(os.path.join(folder, 'data')):
            raise ValueError('Snapshot data symlink nahin ho sakta')
        if not os.path.isfile(os.path.join(folder, 'data')):
            raise ValueError('Snapshot data ghayab hai')
        result.append({'id': name, 'path': target})
    return result


def list_snapshots():
    """Baaki snapshots ki nayi list purane se naye tak dein; kuch na badlein."""
    return _entries()


def snapshot(naam):
    """JSON ya text file ki bilkul waisi naqal snapshots mein rakhein.

    Naam relative ya absolute path hai. Asal bytes mehfooz rehte hain;
    JSON parse nahin hota. Ghayab file aur directory qabool nahin.
    """
    path = os.path.abspath(os.fspath(naam))
    if os.path.islink(path) or not os.path.isfile(path):
        raise ValueError('Sirf maujood regular file ka snapshot ban sakta hai')
    if _inside(path, SNAPSHOTS_DIR):
        raise ValueError('Snapshots folder ka snapshot mana hai')
    entries = _entries()
    number = int(entries[-1]['id']) + 1 if entries else 1
    name = str(number).zfill(12)
    if len(name) != 12:
        raise ValueError('Snapshot had poori ho gayi')
    os.makedirs(SNAPSHOTS_DIR, exist_ok=True)
    folder = os.path.join(SNAPSHOTS_DIR, name)
    os.mkdir(folder)
    try:
        shutil.copy2(path, os.path.join(folder, 'data'))
        with open(os.path.join(folder, 'meta.json'), 'w', encoding='utf-8') as handle:
            json.dump({'path': path}, handle, ensure_ascii=False)
    except BaseException:
        shutil.rmtree(folder)
        raise
    return {'id': name, 'path': path}


def undo():
    """Aakhri naqal asal path par laayein; kamyabi par hi stack se nikalein.

    Khaali stack par None milega. Restore fail ho to snapshot baaqi rahega.
    Target folder maujood hona chahiye. Naqal pehle sibling temporary file
    mein banti hai phir atomic replace hota hai; redo v1 mein nahin hai.
    """
    entries = _entries()
    if not entries:
        return None
    item = entries[-1]
    target = item['path']
    if os.path.islink(target):
        raise ValueError('Symlink target par restore mana hai')
    folder = os.path.join(SNAPSHOTS_DIR, item['id'])
    temporary = target + '.vazir-undo-' + os.urandom(8).hex()
    try:
        with open(temporary, 'xb') as handle:
            with open(os.path.join(folder, 'data'), 'rb') as source:
                shutil.copyfileobj(source, handle)
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary):
            os.remove(temporary)
    shutil.rmtree(folder)
    return dict(item)


if __name__ == '__main__':
    if os.sys.argv[1:] == ['--test']:
        from selftest import run_tests
        run_tests()
    else:
        print('Istemaal: snapshot(naam), undo(), list_snapshots(); test: --test')
