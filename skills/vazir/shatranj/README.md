# SHATRANJ v3 — offline shatranj

Bila bahari package, Python stdlib se ASCII board par khelein. Safed mohre bare aur siyah chhote haroof hain; network nahin chahiye.

## Naye features

- v3 mein `san-history`, `suggest`, `g.san("g1 f3")`, `g.export_san_history()` aur `g.suggest()` shamil hain. Move ka SAN aur check/checkmate ke `+`/`#` markers milte hain.
- Input ab bhi coordinate move hai: `e2 e4`; SAN output ka matlab SAN input parser nahin. Promotion ke liye `a7 a8 n` jaisa teesra harf q/r/b/n dein.
- Castling, en passant, promotion, checkmate aur stalemate sambhale jate hain. `fen`, `load FEN`, `history` aur `undo` bhi hain. API mein `Chess.from_fen()`, `load_fen()`, `to_fen()` aur `undo()` hain.
- Purani `export_history()` numbered coordinate history hai, mukammal SAN PGN nahin. Draw-claim rules shamil nahin; suggestion ko engine ki jeet ki guarantee na samjhein.

## Terminal se misalein

Repository root se:

```sh
python3 skills/vazir/shatranj/vazir_shatranj.py --test
python3 skills/vazir/shatranj/selftest.py --test
python3 skills/vazir/shatranj/vazir_shatranj.py "e2 e4" "e7 e5"
python3 skills/vazir/shatranj/vazir_shatranj.py "e2 e4" "e7 e5" "san-history" "suggest"
python3 skills/vazir/shatranj/vazir_shatranj.py
```

Aakhri command interactive board kholti hai. Wahan `fen`, `history`, `san-history`, `suggest`, `undo` ya `quit` likhein; `load ` ke baad poora FEN dein. Ghalat move API mein `ValueError`, CLI mein exit 2 deta hai.

## Release gate

Push ke baad Actions mein **Skill selftests** ka poora suite PASS ho: har Python skill aur Vazir demo. Sirf SHATRANJ ke tests ka PASS kaafi nahin.
