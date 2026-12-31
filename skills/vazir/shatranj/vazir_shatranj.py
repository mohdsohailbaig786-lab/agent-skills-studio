"""SHATRANJ v1: offline chess, baghair kisi bahari package ke.
Chalao: python vazir_shatranj.py 'e2 e4' 'e7 e5', ya --test.
Bina moves ke interactive board milta hai; 'quit' se band karo.
Input do khane aur ikhtiyari promotion q/r/b/n hai, misal 'a7 a8 n'.
Output ASCII board hai; ghalat move par ValueError ya CLI exit 2 hota hai.
Safed bare aur siyah chhote haroof hain. Network istemal nahin hota.
Castling, en passant aur promotion shamil hain; draw-claim rules nahin.
"""
import copy
import sys


def square(name):
    """Algebraic khane ko row aur column mein badlo."""
    if not isinstance(name, str) or len(name) != 2 or name[0] not in 'abcdefgh' or name[1] not in '12345678':
        raise ValueError('Khana a1 se h8 tak hona chahiye')
    return 8 - int(name[1]), ord(name[0]) - 97


def name(r, c):
    """Row aur column ka algebraic naam do."""
    return chr(97 + c) + str(8 - r)


def color(piece):
    """Mohre ka rang do, khaali khane ka rang nahin."""
    return None if piece == '.' else ('w' if piece.isupper() else 'b')


def other(side):
    """Doosra rang do."""
    return 'b' if side == 'w' else 'w'


class Chess:
    """8x8 board aur baari ke saath qanooni chess ki halat rakho."""
    def __init__(self):
        self.board = [list(s) for s in ('rnbqkbnr', 'pppppppp', '........', '........', '........', '........', 'PPPPPPPP', 'RNBQKBNR')]
        self.turn = 'w'
        self.rights = set('KQkq')
        self.ep = None

    def __str__(self):
        return '\n'.join(str(8-r) + ' ' + ' '.join(row) for r, row in enumerate(self.board)) + '\n  a b c d e f g h'

    def attacked(self, target, by):
        """Pawns aur king samait hamla dekho; pinned mohra bhi hamla karta hai."""
        tr, tc = square(target) if isinstance(target, str) else target
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if color(p) != by:
                    continue
                dr, dc = tr-r, tc-c
                a, b = abs(dr), abs(dc)
                k = p.lower()
                if k == 'p' and dr == (-1 if by == 'w' else 1) and b == 1:
                    return True
                if k == 'n' and (a, b) in ((1, 2), (2, 1)):
                    return True
                if k == 'k' and max(a, b) == 1:
                    return True
                ray = (k in 'bq' and a == b and a > 0) or (k in 'rq' and ((dr == 0) != (dc == 0)))
                if ray and self.clear((r, c), (tr, tc)):
                    return True
        return False

    def clear(self, src, dst):
        """Do khanon ke darmiyan raasta khaali hai ya nahin."""
        r, c = src
        tr, tc = dst
        dr, dc = (tr > r) - (tr < r), (tc > c) - (tc < c)
        r, c = r+dr, c+dc
        while (r, c) != dst:
            if self.board[r][c] != '.':
                return False
            r, c = r+dr, c+dc
        return True

    def in_check(self, side=None):
        """Rang ke badshah par check maloom karo."""
        side = self.turn if side is None else side
        if side not in ('w', 'b'):
            raise ValueError('Rang w ya b hona chahiye')
        king = 'K' if side == 'w' else 'k'
        kings = [(r,c) for r in range(8) for c in range(8) if self.board[r][c] == king]
        if len(kings) != 1:
            raise ValueError('Har rang ka aik badshah lazmi hai')
        return self.attacked(kings[0], other(side))

    def _pseudo(self, src, dst, promotion):
        """Apne badshah ki hifazat ke siwa move ke tamam qawaid dekho."""
        r, c = src
        tr, tc = dst
        p, q = self.board[r][c], self.board[tr][tc]
        side = color(p)
        if side != self.turn or src == dst or color(q) == side or q.lower() == 'k':
            return False
        k = p.lower()
        dr, dc = tr-r, tc-c
        a, b = abs(dr), abs(dc)
        last = k == 'p' and tr in (0, 7)
        if promotion is not None and (promotion not in ('q','r','b','n') or not last):
            return False
        if k == 'p':
            step = -1 if side == 'w' else 1
            if dc == 0 and q == '.':
                return dr == step or (r == (6 if side == 'w' else 1) and dr == 2*step and self.board[r+step][c] == '.')
            return b == 1 and dr == step and (q != '.' or (dst == self.ep and self.board[r][tc] == ('p' if side == 'w' else 'P')))
        if k == 'n':
            return (a,b) in ((1,2),(2,1))
        if k in 'brq':
            ray = (k in 'bq' and a == b and a > 0) or (k in 'rq' and ((dr == 0) != (dc == 0)))
            return bool(ray and self.clear(src, dst))
        if k == 'k':
            if max(a,b) == 1:
                return True
            home = 7 if side == 'w' else 0
            if src != (home,4) or tr != home or tc not in (2,6):
                return False
            right = ('K' if tc == 6 else 'Q')
            right = right if side == 'w' else right.lower()
            rookcol = 7 if tc == 6 else 0
            rook = 'R' if side == 'w' else 'r'
            if right not in self.rights or self.board[home][rookcol] != rook or not self.clear(src,(home,rookcol)) or self.in_check(side):
                return False
            transit = copy.deepcopy(self)
            mid = 5 if tc == 6 else 3
            transit.board[home][4] = '.'
            transit.board[home][mid] = p
            return not transit.in_check(side)
        return False

    def _apply(self, src, dst, promotion):
        """Pehle se jaancha move lagao aur rights, ep aur baari badlo."""
        r,c = src
        tr,tc = dst
        p = self.board[r][c]
        for pos in (src,dst):
            right = {(7,0):'Q',(7,7):'K',(0,0):'q',(0,7):'k'}.get(pos)
            if right:
                self.rights.discard(right)
        if p.lower() == 'k':
            self.rights.difference_update('KQ' if p == 'K' else 'kq')
            if abs(tc-c) == 2:
                rc, end = (7,5) if tc == 6 else (0,3)
                self.board[r][end], self.board[r][rc] = self.board[r][rc], '.'
        if p.lower() == 'p' and dst == self.ep and c != tc and self.board[tr][tc] == '.':
            self.board[r][tc] = '.'
        self.board[r][c] = '.'
        if p.lower() == 'p' and tr in (0,7):
            p = (promotion or 'q').upper() if p.isupper() else (promotion or 'q')
        self.board[tr][tc] = p
        self.ep = ((r+tr)//2,c) if p.lower() == 'p' and abs(tr-r) == 2 else None
        self.turn = other(self.turn)

    def is_legal(self, source, target, promotion=None):
        """Move jaancho; ghalat input par False aur halat tabdeel na karo."""
        try:
            src, dst = square(source), square(target)
            if not self._pseudo(src,dst,promotion):
                return False
            trial = copy.deepcopy(self)
            trial._apply(src,dst,promotion)
            return not trial.in_check(self.turn)
        except (ValueError, TypeError):
            return False

    def move(self, text):
        """Misal e2 e4 lo; najaiz move par board bachao aur ValueError do."""
        if not isinstance(text,str):
            raise ValueError('Move matn hona chahiye')
        parts = text.lower().split()
        if len(parts) not in (2,3):
            raise ValueError('Misal: e2 e4 ya a7 a8 n')
        src,dst = parts[:2]
        promo = parts[2] if len(parts) == 3 else None
        if not self.is_legal(src,dst,promo):
            raise ValueError('Najaiz move: ' + text)
        self._apply(square(src),square(dst),promo)
        return self

    def legal_moves(self):
        """Maujooda baari ke tamam legal moves, promotions samait, do."""
        moves = []
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if color(p) != self.turn:
                    continue
                for tr in range(8):
                    for tc in range(8):
                        promos = ('q','r','b','n') if p.lower() == 'p' and tr in (0,7) else (None,)
                        for promo in promos:
                            s,d = name(r,c), name(tr,tc)
                            if self.is_legal(s,d,promo):
                                moves.append(s+' '+d+(' '+promo if promo else ''))
        return moves

    def status(self):
        """Khel ki halat: playing, check, checkmate ya stalemate do."""
        checked = self.in_check()
        if not self.legal_moves():
            return 'checkmate' if checked else 'stalemate'
        return 'check' if checked else 'playing'


def selftest():
    """Bunyadi offline jaanch chalao; tafseeli jaanch selftest.py mein hai."""
    g = Chess()
    assert len(g.board) == 8 and all(len(row) == 8 for row in g.board)
    assert len(g.legal_moves()) == 20
    assert not g.is_legal('e2','e5') and not g.is_legal('a0','a1')
    g.move('e2 e4').move('e7 e5')
    assert g.turn == 'w' and g.board[4][4] == 'P'
    g = Chess()
    for m in ('f2 f3','e7 e5','g2 g4','d8 h4'):
        g.move(m)
    assert g.status() == 'checkmate'
    print('SHATRANJ basic selftest PASS')


def main(args=None):
    """CLI se moves lo; najaiz input ka saaf paigham do."""
    args = sys.argv[1:] if args is None else args
    if args == ['--test']:
        selftest()
        return 0
    g = Chess()
    try:
        if args:
            for text in args:
                g.move(text)
            print(g)
            print(g.status())
        else:
            while True:
                print(g)
                state = g.status()
                print(g.turn, state)
                if state in ('checkmate','stalemate'):
                    break
                text = input('Move (e2 e4 / quit): ').strip()
                if text.lower() in ('quit','exit'):
                    break
                try:
                    g.move(text)
                except ValueError as exc:
                    print(exc)
        return 0
    except (EOFError, KeyboardInterrupt):
        return 0
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
