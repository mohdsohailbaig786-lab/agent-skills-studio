"""SHATRANJ ki offline tafseeli jaanch: python selftest.py --test.
Sirf stdlib chahiye; nakaami par nonzero exit milta hai, network nahin.
"""
import copy
import unittest
from vazir_shatranj import Chess, square, selftest as basic_test


def position(pieces, turn='w', rights=''):
    """Chhoti test position banao; har rang ka badshah dena lazmi hai."""
    g = Chess()
    g.board = [['.'] * 8 for _ in range(8)]
    for s,p in pieces.items():
        r,c = square(s)
        g.board[r][c] = p
    g.turn, g.rights, g.ep = turn, set(rights), None
    return g


def perft(g, depth):
    """Legal move tree ki ginti se move generator jaancho."""
    if depth == 0:
        return 1
    total = 0
    for m in g.legal_moves():
        h = copy.deepcopy(g)
        h.move(m)
        total += perft(h, depth-1)
    return total


class Tests(unittest.TestCase):
    """Normal, kinare aur nakaam input ke qawaid jaancho."""
    def test_fen_roundtrip(self):
        """Shuru aur darmiyani FEN ke chhe hisse wapas milne chahiye."""
        initial = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1'
        self.assertEqual(Chess().to_fen(), initial)
        g = Chess().move('e2 e4')
        self.assertEqual(g.to_fen(),
            'rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1')
        h = Chess.from_fen(g.to_fen())
        self.assertEqual(h.to_fen(), g.to_fen())
        self.assertEqual(h.legal_moves(), g.legal_moves())
        self.assertEqual(h.export_history(), '')
        g.move('g8 f6').move('g1 f3')
        self.assertEqual((g.halfmove, g.fullmove, g.turn), (2, 2, 'b'))
        h.load_fen(initial)
        self.assertEqual(h.to_fen(), initial)

    def test_fen_invalid_atomic(self):
        """Ghalat FEN purana board, history aur undo na badle."""
        g = Chess().move('e2 e4')
        before = copy.deepcopy(g.__dict__)
        bad = [None, '', '8/8/8/8/8/8/8/8 w - - 0 1',
               '4k3/8/8/8/8/8/8/4K3 x - - 0 1',
               '4k3/8/8/8/8/8/8/4K3 w KK - 0 1',
               '4k3/8/8/8/8/8/8/4K3 w K - 0 1',
               '4k3/8/8/8/8/8/8/4K3 w - a9 0 1',
               '4k3/8/8/8/8/8/8/4K3 w - e6 0 1',
               '4k3/8/8/8/8/8/8/4K3 w - - -1 1',
               '4k3/8/8/8/8/8/8/4K3 w - - 0 0',
               '4k3/8/8/8/8/8/8/4K3 w - - 0.5 1',
               '4k3/8/8/8/8/8/8/4K3 w - - 0 1 extra',
               '4k3/8/8/8/8/8/8/4K2X w - - 0 1',
               '4k3/8/8/8/8/8/8/4K2P w - - 0 1',
               '4k3/8/8/8/8/8/8/4K11 w - - 0 1',
               '4k3/8/8/8/8/8/8/4K4 w - - 0 1']
        for fen in bad:
            with self.subTest(fen=fen):
                with self.assertRaises(ValueError):
                    g.load_fen(fen)
                self.assertEqual(g.__dict__, before)

    def test_history(self):
        """Number, siyah shuruat, promotion aur najaiz move ki history jaancho."""
        g = Chess()
        self.assertEqual(g.export_history(), '')
        g.move(' E2 E4 ').move('e7 e5').move('g1 f3')
        self.assertEqual(g.export_history(), '1. e2e4 e7e5 2. g1f3')
        before = g.export_history()
        with self.assertRaises(ValueError):
            g.move('e2 e5')
        g.legal_moves()
        g.status()
        self.assertEqual(g.export_history(), before)
        h = Chess.from_fen('4k3/8/8/8/8/8/8/4K3 b - - 7 12')
        h.move('e8 d8').move('e1 d1')
        self.assertEqual(h.export_history(), '12... e8d8 13. e1d1')
        h = Chess.from_fen('7k/4P3/8/8/8/8/8/K7 w - - 0 1')
        h.move('e7 e8')
        self.assertEqual(h.export_history(), '1. e7e8q')

    def test_undo(self):
        """Undo se board, ghariyan, baari aur history bilkul wapas aayen."""
        g = Chess()
Sirf stdlib chahiye; nakaami par nonzero exit milta hai, network nahin.
"""
import copy
import unittest
from vazir_shatranj import Chess, square, selftest as basic_test


def position(pieces, turn='w', rights=''):
    """Chhoti test position banao; har rang ka badshah dena lazmi hai."""
    g = Chess()
    g.board = [['.'] * 8 for _ in range(8)]
    for s,p in pieces.items():
        r,c = square(s)
        g.board[r][c] = p
    g.turn, g.rights, g.ep = turn, set(rights), None
    return g


def perft(g, depth):
    """Legal move tree ki ginti se move generator jaancho."""
    if depth == 0:
        return 1
    total = 0
    for m in g.legal_moves():
        h = copy.deepcopy(g)
        h.move(m)
        total += perft(h, depth-1)
    return total


class Tests(unittest.TestCase):
    """Normal, kinare aur nakaam input ke qawaid jaancho."""
    def test_san_v3(self):
        """SAN mein capture, castling, promotion aur ambiguity jaancho."""
        g = Chess()
        self.assertEqual(g.san('g1 f3'), 'Nf3')
        g.move('e2 e4').move('d7 d5')
        self.assertEqual(g.san('e4 d5'), 'exd5')
        g.move('e4 d5')
        self.assertEqual(g.export_san_history(), '1. e4 d5 2. exd5')
        self.assertEqual(g.export_history(), '1. e2e4 d7d5 2. e4d5')
        h = Chess.from_fen('r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1')
        self.assertEqual(h.san('e1 g1'), 'O-O')
        self.assertEqual(h.san('e1 c1'), 'O-O-O')
        h = position({'a1':'K','h8':'k','b1':'N','f1':'N'})
        self.assertEqual(h.san('b1 d2'), 'Nbd2')
        h = Chess.from_fen('7k/4P3/8/8/8/8/8/K7 w - - 0 1')
        self.assertEqual(h.san('e7 e8'), 'e8=Q+')
        h = Chess.from_fen('k7/8/8/3pP3/8/8/8/K7 w - d6 0 2')
        self.assertEqual(h.san('e5 d6'), 'exd6')

    def test_check_marker_v3(self):
        """Check aur mate ke nishan sahi hon aur jaanch halat na badle."""
        g = position({'a1':'K','h8':'k','a2':'R'})
        before = copy.deepcopy(g.__dict__)
        self.assertEqual(g.san('a2 h2'), 'Rh2+')
        self.assertEqual(g.__dict__, before)
        g = Chess()
        for m in ('f2 f3', 'e7 e5', 'g2 g4'):
            g.move(m)
        self.assertEqual(g.san('d8 h4'), 'Qh4#')
        g.move('d8 h4')
        self.assertTrue(g.export_san_history().endswith('Qh4#'))

    def test_suggest_v3(self):
        """Suggestion qanooni aur be-asar ho; mate aur stalemate mein None ho."""
        g = Chess()
        before = copy.deepcopy(g.__dict__)
        move = g.suggest()
        self.assertTrue(g.is_legal(*move.split()))
        self.assertEqual(g.suggest(), move)
        self.assertEqual(g.__dict__, before)
        for m in ('f2 f3', 'e7 e5', 'g2 g4', 'd8 h4'):
            g.move(m)
        self.assertIsNone(g.suggest())
        g = position({'a8':'k','c6':'K','b6':'Q'}, 'b')
        self.assertIsNone(g.suggest())

    def test_fen_roundtrip(self):
        """Shuru aur darmiyani FEN ke chhe hisse wapas milne chahiye."""
        initial = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1'
        self.assertEqual(Chess().to_fen(), initial)
        g = Chess().move('e2 e4')
        self.assertEqual(g.to_fen(),
            'rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1')
        h = Chess.from_fen(g.to_fen())
        self.assertEqual(h.to_fen(), g.to_fen())
        self.assertEqual(h.legal_moves(), g.legal_moves())
        self.assertEqual(h.export_history(), '')
        g.move('g8 f6').move('g1 f3')
        self.assertEqual((g.halfmove, g.fullmove, g.turn), (2, 2, 'b'))
        h.load_fen(initial)
        self.assertEqual(h.to_fen(), initial)

    def test_fen_invalid_atomic(self):
        """Ghalat FEN purana board, history aur undo na badle."""
        g = Chess().move('e2 e4')
        before = copy.deepcopy(g.__dict__)
        bad = [None, '', '8/8/8/8/8/8/8/8 w - - 0 1',
               '4k3/8/8/8/8/8/8/4K3 x - - 0 1',
               '4k3/8/8/8/8/8/8/4K3 w KK - 0 1',
               '4k3/8/8/8/8/8/8/4K3 w K - 0 1',
               '4k3/8/8/8/8/8/8/4K3 w - a9 0 1',
               '4k3/8/8/8/8/8/8/4K3 w - e6 0 1',
               '4k3/8/8/8/8/8/8/4K3 w - - -1 1',
               '4k3/8/8/8/8/8/8/4K3 w - - 0 0',
               '4k3/8/8/8/8/8/8/4K3 w - - 0.5 1',
               '4k3/8/8/8/8/8/8/4K3 w - - 0 1 extra',
               '4k3/8/8/8/8/8/8/4K2X w - - 0 1',
               '4k3/8/8/8/8/8/8/4K2P w - - 0 1',
               '4k3/8/8/8/8/8/8/4K11 w - - 0 1',
               '4k3/8/8/8/8/8/8/4K4 w - - 0 1']
        for fen in bad:
            with self.subTest(fen=fen):
                with self.assertRaises(ValueError):
                    g.load_fen(fen)
                self.assertEqual(g.__dict__, before)

    def test_history(self):
        """Number, siyah shuruat, promotion aur najaiz move ki history jaancho."""
        g = Chess()
        self.assertEqual(g.export_history(), '')
        g.move(' E2 E4 ').move('e7 e5').move('g1 f3')
        self.assertEqual(g.export_history(), '1. e2e4 e7e5 2. g1f3')
        before = g.export_history()
        with self.assertRaises(ValueError):
            g.move('e2 e5')
        g.legal_moves()
        g.status()
        self.assertEqual(g.export_history(), before)
        h = Chess.from_fen('4k3/8/8/8/8/8/8/4K3 b - - 7 12')
        h.move('e8 d8').move('e1 d1')
        self.assertEqual(h.export_history(), '12... e8d8 13. e1d1')
        h = Chess.from_fen('7k/4P3/8/8/8/8/8/K7 w - - 0 1')
        h.move('e7 e8')
        self.assertEqual(h.export_history(), '1. e7e8q')

    def test_undo(self):
        """Undo se board, ghariyan, baari aur history bilkul wapas aayen."""
        g = Chess()
        before = copy.deepcopy(g.__dict__)
        with self.assertRaises(ValueError):
            g.undo()
        self.assertEqual(g.__dict__, before)
        g.move('e2 e4').move('e7 e5').move('g1 f3')
        self.assertIs(g.undo(), g)
        self.assertEqual(g.export_history(), '1. e2e4 e7e5')
        g.move('b1 c3')
        self.assertEqual(g.export_history(), '1. e2e4 e7e5 2. b1c3')
        g.undo().undo().undo()
        self.assertEqual(g.__dict__, before)

    def test_undo_special_moves(self):
        """Castling, en passant, capture aur promotion ke snapshots jaancho."""
        cases = [
            ('r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 5 9', 'e1 g1'),
            ('r3k2r/8/8/8/8/8/8/R3K2R b KQkq - 5 9', 'e8 c8'),
            ('k7/8/8/3pP3/8/8/8/K7 w - d6 0 2', 'e5 d6'),
            ('7k/8/8/8/3Pp3/8/8/K7 b - d3 0 2', 'e4 d3'),
            ('7k/4P3/8/8/8/8/8/K7 w - - 4 8', 'e7 e8 n'),
            ('4k3/8/8/8/8/8/4r3/4K3 b - - 4 8', 'e2 a2'),
            ('r3k3/8/8/8/8/8/8/R3K3 b Qq - 4 8', 'a8 a1')]
        for fen, move in cases:
            with self.subTest(move=move):
                g = Chess.from_fen(fen)
                before = copy.deepcopy(g.__dict__)
                g.move(move)
                self.assertNotEqual(g.to_fen(), fen)
                g.undo()
                self.assertEqual(g.__dict__, before)
                self.assertEqual(g.to_fen(), fen)

    def test_fen_load_clears_history(self):
        """Nayi FEN par purane moves ka undo mumkin nahin."""
        g = Chess().move('e2 e4')
        fen = g.to_fen()
        self.assertIs(g.load_fen(fen), g)
        self.assertEqual(g.export_history(), '')
        with self.assertRaises(ValueError):
            g.undo()
        self.assertEqual(g.to_fen(), fen)

    def test_initial(self):
        basic_test()
        self.assertEqual(perft(Chess(), 2), 400)
        self.assertEqual(perft(Chess(), 3), 8902)

    def test_invalid_atomic(self):
        g = Chess()
        before = copy.deepcopy(g.__dict__)
        for text in ('', 'e2', 'e2 e4 q', 'e2 e5', 'e7 e5', 'a9 a1', 'e1 e2', 'e2 e4 junk', None):
            with self.assertRaises(ValueError):
                g.move(text)
            self.assertEqual(g.__dict__, before)

    def test_sliders(self):
        for piece,good,bad in (('R','d7','e5'),('B','g7','d6'),('Q','g7','e6')):
            g = position({'a1':'K','h8':'k','d4':piece})
            self.assertTrue(g.is_legal('d4',good))
            self.assertFalse(g.is_legal('d4',bad))
        g = position({'a1':'K','h8':'k','d4':'R','d5':'P','g4':'p'})
        self.assertFalse(g.is_legal('d4','d6'))
        self.assertTrue(g.is_legal('d4','g4'))
        self.assertFalse(g.is_legal('d4','h4'))

    def test_knight(self):
        g = position({'a1':'K','h8':'k','d4':'N','d5':'P'})
        self.assertTrue(g.is_legal('d4','e6'))
        self.assertFalse(g.is_legal('d4','e5'))

    def test_pawns(self):
        g = position({'a1':'K','h8':'k','e2':'P','e3':'p','d3':'p'})
        self.assertFalse(g.is_legal('e2','e4'))
        self.assertFalse(g.is_legal('e2','e3'))
        self.assertTrue(g.is_legal('e2','d3'))
        self.assertFalse(g.is_legal('e2','f3'))
        g = position({'a1':'K','h8':'k','e7':'p'}, 'b')
        self.assertTrue(g.is_legal('e7','e5'))
        self.assertFalse(g.is_legal('e7','e8'))

    def test_pin_and_kings(self):
        g = position({'e1':'K','a8':'k','e2':'R','e8':'r'})
        self.assertFalse(g.is_legal('e2','d2'))
        self.assertTrue(g.is_legal('e2','e8'))
        g = position({'e1':'K','e3':'k'})
        self.assertFalse(g.is_legal('e1','e2'))
        g = position({'a1':'K','h8':'k','h1':'R'})
        self.assertFalse(g.is_legal('h1','h8'))

    def test_attacks(self):
        for p,src,dst in (('p','d5','e4'),('n','d5','e3'),('b','d5','g2'),('r','d5','d1'),('q','d5','a2'),('k','d5','e4')):
            g = position({src:p})
            self.assertTrue(g.attacked(dst,'b'))
        g = position({'d5':'p'})
        self.assertFalse(g.attacked('d4','b'))

    def test_castling(self):
        for dst,rookdst in (('g1','f1'),('c1','d1')):
            g = position({'e1':'K','a1':'R','h1':'R','e8':'k'}, rights='KQ')
            self.assertTrue(g.is_legal('e1',dst))
            g.move('e1 '+dst)
            r,c = square(rookdst)
            self.assertEqual(g.board[r][c],'R')
            self.assertFalse(g.rights)
        g = position({'e8':'k','a8':'r','h8':'r','e1':'K'},'b','kq')
        self.assertTrue(g.is_legal('e8','c8'))
        self.assertTrue(g.is_legal('e8','g8'))

    def test_castling_forbidden(self):
        for blocker in ({'f1':'B'}, {'e8':'r'}, {'f8':'r'}, {'g8':'r'}):
            pieces = {'e1':'K','h1':'R','a8':'k'}
            pieces.update(blocker)
            g = position(pieces,rights='K')
            self.assertFalse(g.is_legal('e1','g1'))
        g = position({'e1':'K','a8':'k'},rights='K')
        self.assertFalse(g.is_legal('e1','g1'))
        g = position({'e1':'K','h1':'R','a8':'k'},rights='K')
        for m in ('h1 h2','a8 a7','h2 h1','a7 a8'):
            g.move(m)
        self.assertFalse(g.is_legal('e1','g1'))

    def test_rook_capture_rights(self):
        g = position({'e1':'K','a1':'R','e8':'k','a8':'r'},'b','Qq')
        g.move('a8 a1')
        self.assertNotIn('Q',g.rights)
        self.assertNotIn('q',g.rights)

    def test_en_passant(self):
        g = Chess()
        for m in ('e2 e4','a7 a6','e4 e5','d7 d5'):
            g.move(m)
        self.assertTrue(g.is_legal('e5','d6'))
        h = copy.deepcopy(g)
        h.move('e5 d6')
        self.assertEqual(h.board[3][3],'.')
        self.assertEqual(h.board[2][3],'P')
        g.move('g1 f3').move('a6 a5')
        self.assertFalse(g.is_legal('e5','d6'))
        g = position({'a5':'K','e5':'P','d5':'p','h5':'r','a8':'k'})
        g.ep = square('d6')
        self.assertFalse(g.is_legal('e5','d6'))

    def test_black_en_passant(self):
        g = position({'a1':'K','h8':'k','e4':'p','d2':'P'})
        g.move('d2 d4').move('e4 d3')
        self.assertEqual(g.board[4][3],'.')
        self.assertEqual(g.board[5][3],'p')

    def test_promotion(self):
        for p in 'qrbn':
            g = position({'a1':'K','h8':'k','e7':'P'})
            self.assertIn('e7 e8 '+p,g.legal_moves())
            g.move('e7 e8 '+p)
            self.assertEqual(g.board[0][4],p.upper())
        g = position({'a1':'K','h8':'k','e7':'P'})
        g.move('e7 e8')
        self.assertEqual(g.board[0][4],'Q')
        g = position({'a1':'K','h8':'k','e2':'p','d1':'R'},'b')
        g.move('e2 d1 n')
        self.assertEqual(g.board[7][3],'n')

    def test_stalemate_and_check(self):
        g = position({'a8':'k','c6':'K','b6':'Q'},'b')
        self.assertEqual(g.status(),'stalemate')
        g = position({'a8':'k','c6':'K','a1':'R'},'b')
        self.assertEqual(g.status(),'check')

    def test_generation_does_not_mutate(self):
        g = Chess()
        before = copy.deepcopy(g.__dict__)
        g.legal_moves()
        g.status()
        self.assertEqual(g.__dict__,before)


def selftest():
    """Tamam cases chalao aur nakaami par exit 1 do."""
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not result.wasSuccessful():
        raise SystemExit(1)


if __name__ == '__main__':
    selftest()
    
