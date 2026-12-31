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
