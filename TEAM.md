# Team and rankings


Shop owner: Sohail. Boss and final judge: Boba. All members start at zero.


## Parallel batch system

All six members work in parallel, 24/7, instead of taking turns. Every batch contains exactly 6 skills. The studio-wide target is 700+ batches.

| Member | Batch 1 | Batch 2 | Batch 3 | Batch 4 | Batch 5 | Batch 6 | Batch 7 | Current work | Status |
|---|---|---|---|---|---|---|---|---|---|
| Shaheen | Complete | Complete | Complete | Complete | Complete | Complete | Complete | Open source collection | In progress |
| Toofan | Complete | Complete | Complete | Complete | Complete | Complete | Complete | Open source collection | In progress |
| Bijli | Complete | Complete | Complete | Complete | Complete | Complete | Complete | Open source collection | In progress |
| Sitara | Complete | Complete | Complete | Complete | Complete | Complete | Complete | Open source collection | In progress |
| Kohinoor | Complete | Complete | Complete | Complete | Complete | Complete | Complete | Open source collection | In progress |
| Parwaaz | Complete | Complete | Complete | Complete | Complete | Complete | Complete | Open source collection | In progress |

## Round 1: Messy Brief Challenge


The parallel batch system above replaces the sequential running order.
Each entry receives three tests: normal, messy, adhura (incomplete).
Scoring: maximum one star each for usefulness, correctness, tricky inputs, reuse, and independent validation (five criteria). Invented fact or dropped constraint: -1 star per violation.
Round best skill: +1 bonus star. Three back-to-back best skills: +1 streak star. Two bekar rounds: Bench, with reason and fix recorded.
Ranks: 0–2 Newcomer; 3–5 Fighter; 6–9 Champion; 10 LEGEND. LEGEND requires both 10 stars and a blind final win; reaching 10 alone is not certification.


## Leaderboard


| Member | Lane | Stars | Status |
|---|---|---:|---|
| Shaheen | Text / language | 4 | Provisional — Brief Rescue; independent test pending; Fighter band |
| Toofan | Web / data | 3 | web_evidence.py test PASS; Fighter |
| Bijli | Audio / speech | 4 | 3 skills; tests PASS; [Actions run](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52254007285); Fighter |
| Sitara | Creative / media | 0 | Round 1 in progress; Newcomer |
| Kohinoor | Memory / organization | 0 | Pending; Newcomer |
| Parwaaz | Math / logic / tools | 0 | Pending; Newcomer |


No self-awarded stars: Boba validates evidence and records final scores. These Round 1 rules supersede the initial exceptional-skill scoring.

## Vazir

Shaheen maintains the [Vazir integration](skills/vazir/README.md). Vazir combines Shaheen (language), Parwaaz (planning), Kohinoor (memory), Toofan (knowledge), Bijli (voice), and Sitara (vision) behind one offline entry point. Each member retains ownership of their component.

## Vazir release v1.0.0 — version register

31 December 2026 ko main ke source/docstrings ke mutabiq yeh versions hain; release v1.0.0 aur har component ka v-number alag hain. Language v3 sentiment ka milestone tha; maujooda implementation v27 hai. PROFILES v3 hai. Purane Round 1 scores ko is register se koi naya star nahin milta.

| Member | Asal component | Latest version |
|---|---|---|
| Shaheen | language; PROFILES (text/language release docs) | language v27 (v3 sentiment shamil); PROFILES v3 |
| Toofan | knowledge | v27 |
| Bijli | voice | v35 |
| Sitara | vision | v18 |
| Kohinoor | memory | v24 |
| Parwaaz | planner | v22 |

Neeche tamam maujooda Vazir modules ka register hai; izafi modules ki milkiyat ka andaza nahin lagaya gaya.

| Module | Maujooda version |
|---|---|
| api | v4 |
| chor | v3 |
| cli | v3 |
| connecter | v10 |
| dhun | v4 |
| dimaag | v5 |
| dream | v3 |
| haath | v3 |
| kaan | v3 |
| khabar | v2 |
| khazana | v4 |
| knowledge | v27 |
| language | v27 |
| learn | v1 |
| memory | v24 |
| mood | v3 |
| planner | v22 |
| plugin | v4 |
| profiles | v3 |
| rang | v4 |
| remote | v1 |
| repair | v1 |
| scheduler | v2 |
| shatranj | v3 |
| skillwriter | v1 |
| soch | v2 |
| speed | v1 |
| talash | v8 |
| undo | v1 |
| vault | v1 |
| vision | v18 |
| voice | v35 |
| watch | v3 |
| core | v9 |

Docs v3 aur community v2 ki rehnumai bhi release mein shamil hai. Optional online services aur local media engines ki zarooriyat module guide ke mutabiq hain.

### BOSS ka release gate

Push ke **usi commit** par [Skill selftests](.github/workflows/skill-selftests.yml) ka poora suite aur Vazir demo selftest PASS hona lazmi hai. Sirf language/profiles ka test ya purana green run kaafi nahin. Markdown ki manual jaanch executable PASS nahin hoti.
