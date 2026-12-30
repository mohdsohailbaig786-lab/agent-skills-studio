"""UNDO ke offline imtehaan; python selftest.py --test se chalayein."""
import os
import json
import shutil
import vazir_undo as undo


def run_tests():
    """Alag aarzi folder mein JSON, text, LIFO aur nakaami jaanchein."""
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.undo-test-' + os.urandom(8).hex())
    os.mkdir(root)
    original = undo.SNAPSHOTS_DIR
    undo.SNAPSHOTS_DIR = os.path.join(root, 'snapshots')
    def write(path, data):
        """Test ke bytes file mein likhein."""
        with open(path, 'wb') as handle:
            handle.write(data)
    def read(path):
        """Test ke bytes wapas parhein."""
        with open(path, 'rb') as handle:
            return handle.read()
    def rejected(call):
        """Ghalat input ki nakaami lazmi jaanchein."""
        try:
            call()
        except (ValueError, OSError):
            return
        raise AssertionError('Ghalat input qabool hua')
    try:
        assert undo.list_snapshots() == []
        assert undo.undo() is None
        assert not os.path.exists(undo.SNAPSHOTS_DIR)
        a = os.path.join(root, 'a.json')
        b = os.path.join(root, 'b.txt')
        data = json.dumps({'naam': 'Toofan', 'n': 1}, ensure_ascii=False).encode('utf-8')
        text = 'pehli satr\r\nUrdu: toofan\n'.encode('utf-8')
        write(a, data)
        first = undo.snapshot(a)
        write(a, b'{"n": 2}')
        second = undo.snapshot(a)
        write(a, b'badla')
        write(b, text)
        third = undo.snapshot(b)
        write(b, b'')
        assert undo.list_snapshots() == [first, second, third]
        listed = undo.list_snapshots()
        listed[0]['path'] = 'bad'
        assert undo.list_snapshots()[0] == first
        assert undo.undo() == third and read(b) == text
        assert undo.undo() == second and read(a) == b'{"n": 2}'
        os.remove(a)
        assert undo.undo() == first and read(a) == data
        assert undo.undo() is None
        rejected(lambda: undo.snapshot(os.path.join(root, 'missing.txt')))
        rejected(lambda: undo.snapshot(root))
        item = undo.snapshot(b)
        rejected(lambda: undo.snapshot(os.path.join(undo.SNAPSHOTS_DIR, item['id'], 'data')))
        os.remove(b)
        os.mkdir(b)
        rejected(undo.undo)
        assert undo.list_snapshots() == [item]
        assert not [name for name in os.listdir(root) if '.vazir-undo-' in name]
        os.rmdir(b)
        assert undo.undo() == item and read(b) == text
        empty = os.path.join(root, 'empty.txt')
        write(empty, b'')
        undo.snapshot(empty)
        write(empty, b'x')
        undo.undo()
        assert read(empty) == b''
        old_cwd = os.getcwd()
        try:
            os.chdir(root)
            undo.snapshot('b.txt')
        finally:
            os.chdir(old_cwd)
        assert undo.undo()['path'] == b
        assert undo.list_snapshots() == []
        print('UNDO v1 selftest: PASS (JSON/text bytes, LIFO, empty, missing, relative, restore failure)')
    finally:
        undo.SNAPSHOTS_DIR = original
        shutil.rmtree(root)


if __name__ == '__main__':
    run_tests()
