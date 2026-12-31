# RANG v4 (4.0.0)

RANG offline palette aur gradient banata hai. Sirf Python stdlib chahiye; contrast ke liye repo ka Sitara module reuse hota hai. Commands repo ki root se chalao.

## v4 mein naya kya hai

- `harmony(base, scheme)` se `complementary`, `analogous` aur `triadic` harmonies nikalo; alpha mehfooz rehta hai.
- `gradient_preset(name, steps=5)` ke tayyar presets: `sunset`, `ocean`, `forest`, `aurora`. Dono siray shamil hain.
- `palette_to_css(colors, prefix="rang")` se `:root` mein `--rang-1` jaisay numbered CSS variables lo. CLI JSON mein `export_css: true` se `css` key milti hai; `css_prefix` se naam badlo. Prefix harf ya underscore se shuru ho, aagay haroof, digits, underscore ya hyphen hon.

## Pehle ke features bhi maujood hain

`complementary`, `analogous`, `triadic`, `monochromatic` palettes, apna start/end gradient, hex/RGB tabdeeli, alpha, warm/cool/neutral temperature aur siyah/safed matn ka intikhab. `simulation` mein `protanopia`, `deuteranopia`, `tritanopia` milte hain. `report: true` har simt ke rang-jore ka AA/AAA normal/large contrast report deta hai; simulation ke saath us ka report bhi milta hai. Simulation andazati hai, mukammal accessibility audit nahin.

## CLI misaalein

```sh
# Buniyadi palette aur triadic harmony
python3 skills/vazir/rang/vazir_rang.py --data '{"base":"#369","scheme":"triadic"}'
# Tayyar ocean gradient aur CSS export
python3 skills/vazir/rang/vazir_rang.py --data '{"preset":"ocean","steps":5,"export_css":true,"css_prefix":"brand"}'
# Apna gradient, alpha aur contrast report
python3 skills/vazir/rang/vazir_rang.py --data '{"base":"#ff000080","end":"#ffffffff","steps":5,"report":true}'
# Rang dekhne ki simulation aur report
python3 skills/vazir/rang/vazir_rang.py --data '{"base":"#369","simulation":"protanopia","report":true}'
# Offline selftest
python3 skills/vazir/rang/vazir_rang.py --test
```

## Dakhla aur nateeja

`base` ke liye `#RGB`, `#RRGGBB`, `#RRGGBBAA` ya teen 0..255 integers do; named colors nahin. `preset` ke saath `base` ya `end` na do. Gradient ke `steps` integer 2..4096 hain; contrast report zyada se zyada 256 rang leta hai. Alpha contrast safed canvas par composite hota hai.

Nateeja JSON mein `version`, `base`, `scheme`, `colors` deta hai; har rang ke `hex`, `rgb`, `text`, `temperature`, aur alpha walay rang ke `rgba` aur `alpha` milte hain. Naye options band hon to purana buniyadi dhancha rehta hai. Ghalat dakhla CLI par error aur exit 2 deta hai.

## Release gate

Push ke baad GitHub Actions ka **Skill selftests** workflow poore Python skill suite aur Vazir demo ki jaanch karta hai. Sirf RANG ka local test release gate nahin; usi pushed commit ka poora workflow PASS hona zaroori hai.
