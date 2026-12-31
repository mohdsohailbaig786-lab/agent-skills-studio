"""SHATRANJ v3: offline chess, baghair kisi bahari package ke.
Naya advisory API: g.material_report() aur CLI material: detached counts, points, white-minus-black balance.
Chalao: python vazir_shatranj.py 'e2 e4' 'e7 e5', ya --test.
Bina moves ke interactive board milta hai; 'quit' se band karo.
Input do khane aur ikhtiyari promotion q/r/b/n hai, misal 'a7 a8 n'.
Output ASCII board hai; ghalat move par ValueError ya CLI exit 2 hota hai.
Safed bare aur siyah chhote haroof hain. Network istemal nahin hota.
Castling, en passant aur promotion shamil hain; draw-claim rules nahin.
API: Chess.from_fen(matn), g.load_fen(matn), g.to_fen(), g.undo().
g.export_history() numbered coordinate list deta hai, mukammal SAN PGN nahin.
CLI: fen, load FEN, history, undo; naya san-history aur suggest.
API: g.san('g1 f3') -> Nf3; g.export_san_history(); g.suggest().
Move par SAN aur +/# marker dikhta hai; purani coordinate history wahi hai.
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
        self.halfmove, self.fullmove = 0, 1
        self.history, self._undo = [], []

    def to_fen(self):
        """Board, baari, rights, ep aur dono ghariyan FEN mein do."""
        ranks = []
        for row in self.board:
            text, empty = '', 0
            for piece in row:
                if piece == '.':
                    empty += 1
                else:
                    text += (str(empty) if empty else '') + piece
                    empty = 0
            ranks.append(text + (str(empty) if empty else ''))
        rights = ''.join(k for k in 'KQkq' if k in self.rights) or '-'
        ep = '-' if self.ep is None else name(*self.ep)
        return ' '.join(('/'.join(ranks), self.turn, rights, ep,
                         str(self.halfmove), str(self.fullmove)))

    @classmethod
    def from_fen(cls, text):
        """Chhe hisson wali FEN se naya khel banao; history khaali hogi."""
        return cls().load_fen(text)

    def load_fen(self, text):
        """FEN jaanch kar lagao; ghalat matn par purani halat na badlo.

        Yeh format aur bunyadi halat ki jaanch hai, poori game ki sanad nahin.
        Kamyab load par purani history aur undo saaf ho jate hain.
        """
        if not isinstance(text, str) or len(text.split()) != 6:
            raise ValueError('FEN ke chhe hisse lazmi hain')
        placement, turn, rights, ep, half, full = text.split()
        board = []
        for rank in placement.split('/'):
            row = []
            previous_digit = False
            for token in rank:
                if token in '12345678':
                    if previous_digit:
                        raise ValueError('FEN mein musalsal adad nahin')
                    row.extend('.' * int(token))
                    previous_digit = True
                elif token in 'prnbqkPRNBQK':
                    row.append(token)
                    previous_digit = False
                else:
                    raise ValueError('FEN ka mohra ya adad ghalat hai')
            if len(row) != 8:
                raise ValueError('FEN ki har saf mein aath khane hon')
            board.append(row)
        if len(board) != 8 or turn not in ('w', 'b'):
            raise ValueError('FEN board ya baari ghalat hai')
        pieces = ''.join(''.join(row) for row in board)
        if pieces.count('K') != 1 or pieces.count('k') != 1:
            raise ValueError('Har rang ka aik badshah lazmi hai')
        if any(p.lower() == 'p' for p in board[0] + board[7]):
            raise ValueError('Pawn pehli ya aakhri saf par nahin ho sakta')
        if rights != '-' and (not rights or any(k not in 'KQkq' for k in rights)
                              or len(set(rights)) != len(rights)):
            raise ValueError('FEN castling rights ghalat hain')
        castling = set() if rights == '-' else set(rights)
        for k, king, rook, r, c in (('K','K','R',7,7), ('Q','K','R',7,0),
                                   ('k','k','r',0,7), ('q','k','r',0,0)):
            if k in castling and (board[r][4] != king or board[r][c] != rook):
                raise ValueError('Castling ke liye asal king aur rook lazmi hain')
        target = None if ep == '-' else square(ep)
        if target is not None:
            r, c = target
            pawnrow, pawn = (3, 'p') if turn == 'w' else (4, 'P')
            origin = 1 if turn == 'w' else 6
            if (r != (2 if turn == 'w' else 5) or board[r][c] != '.'
                    or board[pawnrow][c] != pawn or board[origin][c] != '.'):
                raise ValueError('FEN en passant khana ghalat hai')
        if (not half or not full or any(c not in '0123456789' for c in half + full)
                or int(full) < 1):
            raise ValueError('FEN ghariyan ghair manfi hon aur move number aik se shuru ho')
        self.board, self.turn, self.rights, self.ep = board, turn, castling, target
        self.halfmove, self.fullmove = int(half), int(full)
        self.history, self._undo = [], []
        return self

    def export_history(self):
        """Number wali coordinate list do; yeh PGN jaisi hai, SAN PGN nahin.

        Misal: 1. e2e4 e7e5 2. g1f3; khaali history ka jawab khaali matn hai.
        FEN se siyah baari shuru ho to 12... jaisa number aata hai.
        """
        tokens = []
        for i, (side, number, move) in enumerate(self.history):
            if side == 'w':
                tokens.append(str(number) + '.')
            elif i == 0 or self.history[i-1][:2] != ('w', number):
                tokens.append(str(number) + '...')
            tokens.append(move)
        return ' '.join(tokens)

    def undo(self):
        """Aakhri kamyab move poori halat samait wapas lo; khaali ho to ValueError."""
        if not self._undo:
            raise ValueError('Wapas lene ke liye koi move nahin')
        (self.board, self.turn, self.rights, self.ep,
         self.halfmove, self.fullmove) = self._undo.pop()
        self.history.pop()
        return self

    def pawn_structure(self):
        """Return both sides' geometric pawn structure without changing state.

        Doubled files have >=2 friendly pawns; isolated pawns have no friendly
        pawn on either adjacent file. Passed pawns have no opposing pawn
        strictly ahead on their own/adjacent files (white moves to rank 8).
        Categories can overlap; this ignores tactics, blockers, en passant,
        king safety and whether a passed pawn can actually promote.
        """
        pawns = {side: [(r, c) for r in range(8) for c in range(8)
                        if self.board[r][c] == piece]
                 for side, piece in (('w', 'P'), ('b', 'p'))}
        result = {}
        for side in ('w', 'b'):
            own = pawns[side]
            enemy = pawns['b' if side == 'w' else 'w']
            counts = {c: sum(pc == c for _, pc in own) for c in range(8)}
            result[side] = {
                'doubled_files': ['abcdefgh'[c] for c in range(8) if counts[c] >= 2],
                'isolated': sorted(name(r, c) for r, c in own
                                   if not any(abs(pc - c) == 1 for _, pc in own)),
                'passed': sorted(name(r, c) for r, c in own if not any(
                    abs(pc - c) <= 1 and (pr < r if side == 'w' else pr > r)
                    for pr, pc in enemy))}
        return result

    def material_report(self):
        """Detached material inventory, white-minus-black pawn-unit balance.

        Pawn=1, knight/bishop=3, rook=5, queen=9; kings counted but not valued.
        Counts include promoted pieces; this is not capture history, position
        evaluation, draw adjudication or a promise about the winning side.
        """
        counts = {side: {piece: 0 for piece in 'PNBRQK'} for side in ('w', 'b')}
        for row in self.board:
            for piece in row:
                if piece != '.':
                    counts[color(piece)][piece.upper()] += 1
        values = {'P': 1, 'N': 3, 'B': 3, 'R': 5, 'Q': 9, 'K': 0}
        points = {side: sum(counts[side][piece] * value for piece, value in values.items())
                  for side in ('w', 'b')}
        return {'counts': counts, 'points': points, 'balance': points['w'] - points['b']}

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
        pawn_move = p.lower() == 'p'
        capture = self.board[tr][tc] != '.' or (pawn_move and dst == self.ep and c != tc)
        self.halfmove = 0 if pawn_move or capture else self.halfmove + 1
        if self.turn == 'b':
            self.fullmove += 1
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
        before = ([row[:] for row in self.board], self.turn, set(self.rights),
                  self.ep, self.halfmove, self.fullmove)
        record = (self.turn, self.fullmove, src + dst + (promo or (
            'q' if self.board[square(src)[0]][square(src)[1]].lower() == 'p'
            and square(dst)[0] in (0, 7) else '')))
        self._apply(square(src),square(dst),promo)
        self._undo.append(before)
        self.history.append(record)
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

    def checking_moves(self):
        """List legal checks and mate-in-one moves, without changing this game.

        Deterministic coordinate order from legal_moves(); promotions remain
        distinct. One ply only, not a best-move search or forced-mate proof.
        Each row contains move and mate (whether the opponent has no reply).
        """
        result = []
        for move in self.legal_moves():
            probe = copy.deepcopy(self)
            probe.move(move)
            if probe.in_check():
                result.append({'move': move, 'mate': not bool(probe.legal_moves())})
        return result

    def threat_report(self, side=None):
        """List attacked pieces of side (default turn), with geometric defense.

        Pinned attackers/defenders count, as in attacked(). This is not legal
        capture analysis, a hanging-piece verdict, or a best-move evaluation.
        Includes kings; square order is algebraic. State stays untouched.
        """
        side = self.turn if side is None else side
        if not isinstance(side, str) or side not in ('w', 'b'):
            raise ValueError('side must be w or b')
        pieces = []
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if color(piece) == side and self.attacked((r, c), other(side)):
                    pieces.append({'square': name(r, c), 'piece': piece,
                                   'defended': self.attacked((r, c), side)})
        return {'side': side, 'pieces': sorted(pieces, key=lambda p: p['square'])}

    def mobility_report(self):
        """Current-turn legal move inventory by source square and piece type.

        Promotions count as distinct moves. Only side to move is measured;
        this is not a position score, attack map or search recommendation.
        Board, turn, clocks and both histories remain unchanged.
        """
        moves = self.legal_moves()
        sources = {}
        pieces = {p: 0 for p in 'PNBRQK'}
        for move in moves:
            src = move.split()[0]
            sources[src] = sources.get(src, 0) + 1
            r, c = square(src)
            pieces[self.board[r][c].upper()] += 1
        return {'turn': self.turn, 'total': len(moves),
                'by_source': dict(sorted(sources.items())), 'by_piece': pieces}

    def perft(self, depth=1):
        """Count legal move paths at exactly depth 0, 1 or 2 (bounded audit).

        Return depth, nodes and a sorted root-move divide. Depth zero is one
        empty path, including terminal positions; at positive depths terminal
        positions yield zero. Counts include all four promotions and special
        moves through existing legality rules. No repetition/draw adjudication,
        scoring or search heuristic. Board, clocks and histories stay intact.
        The shallow bound keeps this stdlib move-generator diagnostic modest.
        """
        if type(depth) is not int or not 0 <= depth <= 2:
            raise ValueError('depth must be an integer from 0 to 2')
        if depth == 0:
            return {'depth': 0, 'nodes': 1, 'divide': {}}
        divide = {}
        for text in sorted(self.legal_moves()):
            if depth == 1:
                divide[text] = 1
            else:
                trial = copy.deepcopy(self)
                trial.move(text)
                divide[text] = len(trial.legal_moves())
        return {'depth': depth, 'nodes': sum(divide.values()), 'divide': divide}

    def san(self, text):
        """Qanooni coordinate move ka SAN do; asal halat ko na chhero."""
        if not isinstance(text, str):
            raise ValueError('Move matn hona chahiye')
        parts = text.lower().split()
        if len(parts) not in (2, 3) or not self.is_legal(*parts):
            raise ValueError('Najaiz move: ' + text)
        source, target = parts[:2]
        promotion = parts[2] if len(parts) == 3 else None
        r, c = square(source)
        tr, tc = square(target)
        piece = self.board[r][c].upper()
        capture = self.board[tr][tc] != '.' or (piece == 'P' and c != tc)
        if piece == 'K' and abs(tc-c) == 2:
            result = 'O-O' if tc == 6 else 'O-O-O'
        elif piece == 'P':
            result = (source[0] + 'x' if capture else '') + target
            if tr in (0, 7):
                result += '=' + (promotion or 'q').upper()
        else:
            rivals = []
            for rr in range(8):
                for cc in range(8):
                    s = name(rr, cc)
                    if (s != source and self.board[rr][cc] == self.board[r][c]
                            and self.is_legal(s, target)):
                        rivals.append(s)
            disambiguation = ''
            if rivals:
                if all(s[0] != source[0] for s in rivals):
                    disambiguation = source[0]
                elif all(s[1] != source[1] for s in rivals):
                    disambiguation = source[1]
                else:
                    disambiguation = source
            result = piece + disambiguation + ('x' if capture else '') + target
        trial = copy.deepcopy(self)
        trial._apply((r, c), (tr, tc), promotion)
        if trial.in_check():
            result += '+' if trial.legal_moves() else '#'
        return result

    def suggest(self):
        """Pehla qanooni coordinate move do; khel khatam ho to None do.

        Yeh deterministic madad hai, behtareen chaal ka dawa nahin.
        Board, history aur undo bilkul nahin badalte.
        """
        moves = self.legal_moves()
        return moves[0] if moves else None

    def export_san_history(self):
        """Purane snapshots se number wali SAN history do; asal khel na badlo."""
        records = []
        for snapshot, (side, number, move) in zip(self._undo, self.history):
            trial = Chess()
            (trial.board, trial.turn, trial.rights, trial.ep,
             trial.halfmove, trial.fullmove) = copy.deepcopy(snapshot)
            text = move[:2] + ' ' + move[2:4]
            if len(move) > 4:
                text += ' ' + move[4:]
            records.append((side, number, trial.san(text)))
        trial = Chess()
        trial.history = records
        return trial.export_history()

    def status(self):
        """Khel ki halat: playing, check, checkmate ya stalemate do."""
        checked = self.in_check()
        if not self.legal_moves():
            return 'checkmate' if checked else 'stalemate'
        return 'check' if checked else 'playing'


def _material_report_selftest():
    g = Chess()
    before = g.to_fen(), copy.deepcopy(g.history), copy.deepcopy(g._undo)
    report = g.material_report()
    assert report['points'] == {'w': 39, 'b': 39} and report['balance'] == 0
    assert report['counts']['w'] == {'P': 8, 'N': 2, 'B': 2, 'R': 2, 'Q': 1, 'K': 1}
    report['counts']['w']['Q'] = 99
    assert g.material_report()['counts']['w']['Q'] == 1
    assert (g.to_fen(), g.history, g._undo) == before
    for move in ('e2 e4', 'd7 d5', 'e4 d5'):
        g.move(move)
    assert g.material_report()['balance'] == 1
    g.undo()
    assert g.material_report()['balance'] == 0
    g = Chess.from_fen('4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1')
    assert g.material_report()['balance'] == 0
    g.move('e5 d6')
    assert g.material_report()['counts']['b']['P'] == 0
    assert g.material_report()['balance'] == 1
    g.undo()
    assert g.material_report()['balance'] == 0
    g = Chess.from_fen('4k3/P7/8/8/8/8/8/4K3 w - - 0 1')
    g.move('a7 a8 n')
    assert g.material_report()['counts']['w']['P'] == 0
    assert g.material_report()['points']['w'] == 3
    g.undo()
    assert g.material_report()['points']['w'] == 1
    assert Chess.from_fen('4k3/8/8/8/8/8/8/Q2QK3 w - - 0 1').material_report()['balance'] == 18
    print('SHATRANJ material_report selftest PASS')


def _perft_selftest():
    g = Chess()
    before = copy.deepcopy(g.__dict__)
    assert g.perft(0) == {'depth': 0, 'nodes': 1, 'divide': {}}
    assert g.perft(1)['nodes'] == 20
    report = g.perft(2)
    assert report['nodes'] == 400 and len(report['divide']) == 20
    assert set(report['divide'].values()) == {20}
    assert g.__dict__ == before
    report['divide'].clear()
    assert g.__dict__ == before
    for move in ('f2 f3', 'e7 e5', 'g2 g4', 'd8 h4'):
        g.move(move)
    before = copy.deepcopy(g.__dict__)
    assert g.perft(1)['nodes'] == g.perft(2)['nodes'] == 0
    assert g.perft(0)['nodes'] == 1 and g.__dict__ == before
    g = Chess.from_fen('7k/P7/8/8/8/8/8/7K w - - 0 1')
    assert all('a7 a8 ' + piece in g.perft(1)['divide'] for piece in 'qrbn')
    g = Chess.from_fen('7k/8/8/3pP3/8/8/8/K7 w - d6 0 1')
    assert 'e5 d6' in g.perft(1)['divide']
    g = Chess.from_fen('4k3/8/8/8/8/8/8/R3K2R w KQ - 0 1')
    assert {'e1 g1', 'e1 c1'} <= g.perft(1)['divide'].keys()
    for bad in (True, -1, 3, 1.0, None):
        try:
            g.perft(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid perft depth accepted')
    print('SHATRANJ perft selftest PASS')


def _mobility_report_selftest():
    g = Chess()
    before = copy.deepcopy(g.__dict__)
    r = g.mobility_report()
    assert r['turn'] == 'w' and r['total'] == 20
    assert r['by_piece'] == {'P': 16, 'N': 4, 'B': 0, 'R': 0, 'Q': 0, 'K': 0}
    assert r['by_source']['b1'] == 2 and len(r['by_source']) == 10
    assert sum(r['by_source'].values()) == sum(r['by_piece'].values()) == r['total']
    r['by_source'].clear()
    assert g.__dict__ == before
    g.move('e2 e4')
    assert g.mobility_report()['turn'] == 'b'
    assert g.mobility_report()['total'] == 20
    g = Chess.from_fen('7k/P7/8/8/8/8/8/7K w - - 0 1')
    assert g.mobility_report()['by_source']['a7'] == 4
    for fen in ('7k/6Q1/5K2/8/8/8/8/8 b - - 0 1',
                '7k/5Q2/6K1/8/8/8/8/8 b - - 0 1'):
        g = Chess.from_fen(fen)
        before = copy.deepcopy(g.__dict__)
        assert g.mobility_report()['total'] == 0
        assert g.__dict__ == before



def _threat_report_selftest():
    g = Chess()
    before = copy.deepcopy(g.__dict__)
    assert g.threat_report() == {'side': 'w', 'pieces': []}
    assert g.threat_report('b') == {'side': 'b', 'pieces': []}
    assert g.__dict__ == before
    g = Chess.from_fen('4k3/8/8/8/8/2b5/8/R6K w - - 0 1')
    before = copy.deepcopy(g.__dict__)
    assert g.threat_report()['pieces'] == [{'square': 'a1', 'piece': 'R', 'defended': False}]
    defended = Chess.from_fen('4k3/8/8/8/8/2b5/8/RR5K w - - 0 1')
    assert defended.threat_report()['pieces'] == [{'square': 'a1', 'piece': 'R', 'defended': True}]
    pawn = Chess.from_fen('4k3/8/8/8/8/2p5/1R6/4K3 w - - 0 1')
    assert pawn.threat_report()['pieces'][0]['square'] == 'b2'
    checked = Chess.from_fen('4r1k1/8/8/8/8/8/8/4K3 w - - 0 1')
    assert checked.threat_report()['pieces'] == [{'square': 'e1', 'piece': 'K', 'defended': False}]
    r = g.threat_report()
    r['pieces'][0]['piece'] = 'changed'
    assert g.__dict__ == before
    for bad in ('white', '', True, 1, []):
        try:
            g.threat_report(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid side accepted')
    print('SHATRANJ threat_report selftest PASS')


def _pawn_structure_selftest():
    g = Chess()
    before = copy.deepcopy(g.__dict__)
    empty = {'doubled_files': [], 'isolated': [], 'passed': []}
    assert g.pawn_structure() == {'w': empty, 'b': empty}
    assert g.__dict__ == before
    g = Chess.from_fen('7k/8/p7/8/P1p5/P7/8/7K w - - 0 1')
    before = copy.deepcopy(g.__dict__)
    report = g.pawn_structure()
    assert report['w'] == {'doubled_files': ['a'], 'isolated': ['a3', 'a4'], 'passed': []}
    assert report['b'] == {'doubled_files': [], 'isolated': ['a6', 'c4'], 'passed': ['c4']}
    report['w']['isolated'].clear()
    assert g.__dict__ == before
    g = Chess.from_fen('7k/8/8/pP6/8/8/8/7K w - - 0 1')
    assert g.pawn_structure()['w']['passed'] == ['b5']
    assert g.pawn_structure()['b']['passed'] == ['a5']
    g.move('h1 h2')
    g.undo()
    assert g.pawn_structure()['w']['passed'] == ['b5']
    g = Chess.from_fen('7k/8/8/8/8/8/8/7K w - - 0 1')
    assert g.pawn_structure() == {'w': empty, 'b': empty}
    print('SHATRANJ pawn_structure selftest PASS')


def _checking_moves_selftest():
    g = Chess()
    before = copy.deepcopy(g.__dict__)
    assert g.checking_moves() == [] and g.__dict__ == before
    for move in ('f2 f3', 'e7 e5', 'g2 g4'):
        g.move(move)
    before = copy.deepcopy(g.__dict__)
    report = g.checking_moves()
    assert {'move': 'd8 h4', 'mate': True} in report
    for row in report:
        probe = copy.deepcopy(g)
        probe.move(row['move'])
        assert probe.in_check() and row['mate'] == (probe.status() == 'checkmate')
    report.clear()
    assert g.__dict__ == before and g.checking_moves()
    g.move('d8 h4')
    assert g.checking_moves() == []
    g = Chess.from_fen('7k/P7/8/8/8/8/8/7K w - - 0 1')
    moves = {r['move'] for r in g.checking_moves()}
    assert 'a7 a8 q' in moves and 'a7 a8 r' in moves
    assert 'a7 a8 b' not in moves and 'a7 a8 n' not in moves
    g = Chess.from_fen('7k/5Q2/6K1/8/8/8/8/8 b - - 0 1')
    assert g.status() == 'stalemate' and g.checking_moves() == []
    print('SHATRANJ checking_moves selftest PASS')


def selftest():
    _checking_moves_selftest()
    _pawn_structure_selftest()
    _threat_report_selftest()
    _mobility_report_selftest()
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
    _material_report_selftest()
    _perft_selftest()
    print('SHATRANJ basic selftest PASS')


def command(g, text):
    """Purane moves aur naye fen, load, history, undo hukm chalao."""
    if text.strip().lower() == 'fen':
        print(g.to_fen())
    elif text.strip().lower() == 'material':
        import json
        print(json.dumps(g.material_report(), sort_keys=True))
    elif text.strip().lower() == 'history':
        print(g.export_history())
    elif text.strip().lower() == 'san-history':
        print(g.export_san_history())
    elif text.strip().lower() == 'suggest':
        move = g.suggest()
        print((move + ' (' + g.san(move) + ')') if move else 'Koi qanooni move nahin')
    elif text.strip().lower() == 'undo':
        g.undo()
    elif text.strip().lower().startswith('load '):
        g.load_fen(text.strip()[5:])
    else:
        notation = g.san(text)
        g.move(text)
        print(notation)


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
                command(g, text)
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
                    command(g, text)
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
    
