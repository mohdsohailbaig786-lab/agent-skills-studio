# Vazir

One offline Python entry point for the six Studio skills. Requests select a module explicitly; Vazir does not execute a planner's task list or turn document text into commands.

From the repository root:

    python3 skills/vazir/vazir.py language '{"text":"Kal موسم kaisa hai?"}'
    python3 skills/vazir/vazir.py planner '{"goal":"Draft; Review; Publish"}'
    python3 skills/vazir/vazir.py --test

| Route | JSON fields | Result |
|---|---|---|
| language (Shaheen) | text | Text analysis; romanization is not translation |
| planner (Parwaaz) | goal, optional tasks | Ordered tasks and clarification questions |
| memory (Kohinoor) | path, action (save/recall/forget), category, key as applicable, value for save | Local JSON memory result |
| knowledge (Toofan) | path, query, optional limit | Ranked text passages with source and line citations, plus warnings |
| voice (Bijli) | text, optional output path | Phoneme tokens or a new WAV tone file, not spoken audio |
| vision (Sitara) | path, optional lang | Local OCR text, layout and confidence |

Output is JSON; invalid requests and module errors return a nonzero exit status. Keep caller-owned memory and output files out of Git. Memory is not encrypted and requires a single writer. OCR runtime requires local Pillow, Tesseract 5 and selected language data; the integration selftest does not require those tools. No network or paid API is used.

The selftest covers normal local requests, mixed-script text, incomplete requests and expected failures. The Vision route is tested with a stub, not live OCR. GitHub's Skill selftests workflow runs the integration and component selftests on pushes.
