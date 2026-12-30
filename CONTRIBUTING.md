# Hissa lene ka tareeqa — COMMUNITY v1

Naye contributor ko khush aamdeed! Agent Skills Studio mein chhoti, azad aur kaam ki skills banate hain.

## Shuru kaise karein

1. Repo ko fork aur clone karein; latest main se apni chhoti branch banayein.
2. README.md se project samjhein aur [SKILL_FORMAT.md](SKILL_FORMAT.md) lazmi padhein. Maujooda skills/ mein milti-julti skill dekh kar duplication se bachein.
3. Apne module ke skills/<member>/ folder mein ek wazeh naam wali skill banayein. Kaam aur had pehle tay karein; ghair-mutaliq files na badlein.

## Skill kaise banayein aur add karein

- SKILL_FORMAT.md ki pairwi karein: halka, alag Python module; standard library aur offline kaam ko tarjeeh dein.
- Shuru ki usage docstring mein maqsad, command/misaal, inputs, outputs, nakaami ka rawayya aur network zaroorat likhein. Import par koi side effect na ho.
- Sirf tasdeeq-shuda muft API istemal karein. Muft hona tasdeeq na ho to offline fallback ya saaf inkar rakhein; paid rasta, keys, private input aur binary output Git mein na daalein.
- selftest() aur if __name__ == "__main__": ke neeche --test entry point dein. Normal, edge aur failure cases cover karein; external calls mock karein. Tests offline, deterministic aur secret-free hon.
- Nayi skill ko git add skills/<member>/<skill>.py se stage karein. **Ek skill, ek commit** rakhein; ghair-mutaliq tabdeeliyan alag rakhein. Gallery ke liye SKILLS.md mein usi module ke neeche naam, link aur ek line ka durust ta'aruf update karein.

## Test aur selftest gate

Repo root se chalayein:

~~~sh
python3 skills/<member>/<skill>.py --test
python3 skills/vazir/vazir.py --test
~~~

Pehli command mein asli member aur file ka naam rakhein. Markdown instruction skill ko uske acceptance cases se manually jaanchein; use executable test pass na kahein. Har Python skill ka selftest --test se chalna chahiye. Test ka asal nateeja aur limitations note karein; bina chalaye pass na likhein.

## Pull request ka tareeqa

1. git diff --check aur staged diff dekhein: sirf maqsood files hon, secrets ya generated outputs na hon.
2. Ek skill ka ek saaf commit banayein, apni branch push karein aur main ke liye PR kholein.
3. PR mein maqsad, badli files, commands aur asal test results, limitations aur commit link dein. Reviewer ki feedback ko isi scope mein hal karein.
4. Push ke baad GitHub Actions dekhein: apni files ki wajah se koi failure na chhorein. Doosre module ka failure ho to job/run link aur wajah note karein, uski files na chherein aur apna kaam jari rakhein.
5. Review aur project ke merge qawaid ki pairwi karein; baghair ijazat doosron ka kaam overwrite na karein.

## Chhota code of conduct

Izzat aur sabr se baat karein. Tanqeed kaam par ho, shakhs par nahin. Harassment, nafrat aur private maloomat ki tashheer se bachein. Ikhtilaf ya masla ho to maintainer ko mehdood, zaroori tafseel dein; sensitive data public issue mein na daalein.
