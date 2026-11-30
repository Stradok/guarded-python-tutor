# 16 — Final report plan (from the module's own instructions)

Sources read 2026-11-24 (local, not in git): `Finalreportinstructions/` = Final Report Guidance 26/27, Final Report Marking Scheme 26/27, Honours Ethics Guide, pro forma (docx), LaTeX template, sample reports.
**The report is written by the student.** This file is the plan and evidence map; declare AI assistance truthfully (the pro forma carries an "own original work" declaration).

## Hard rules
- Main body 9,000-11,000 words (target ~10,000), excluding contents, figures/tables, references, appendices. **Over 11,000 = 10% of the mark deducted.** Use appendices for detail.
- Due Fri 9 Apr 2027, 15:00 (video Thu 15 Apr 2027). Submit report + Turnitin copy named `Name_Final_Report_2627`; **full code as a zip via Grade Centre** (+ optional link to GitHub in the report). A demo of the artefact to supervisor and second marker takes place between submission and the poster event.
- Format: use the pro forma front page (title, name, programme, ID, supervisor, second marker, word count, **aligned SDGs**, signed originality statement); no first person; Calibri 12 pt, 1.5 spacing (or the Overleaf template); new page per chapter; numbered sub-sections; page numbers; captions (figure below, table above) and every figure/table explicitly discussed in the text; an un-numbered synopsis paragraph at the start of each chapter after the first.
- Check Turnitin similarity repeatedly (24 h turnaround), not only on the last day.

## Marking scheme (100) and where the effort should go
| Part | Marks | What they look for |
|---|---|---|
| Abstract | 5 | 250-350 words: why, objective, approach/technology, solution, key findings (including the ending) |
| Literature and technology review UPDATE | 10 | Chapter opens with "Improvements since Interim Report" (bulleted: what changed and why, e.g. interim feedback); critical, well referenced |
| **Execution** | **45** | Detailed, justified account of how the artefact/experiment was built and run, linked to objectives and the review; completely clear how it was executed |
| Evaluation, discussion, conclusion, further work | 25 | Clear results, thorough discussion linked to the literature, extent to which RQs were answered, critical self-analysis, further work |
| LSEP issues | 5 | Legal, Social, Ethical AND Professional, each covered |
| Format, appearance, referencing | 5 | |
| Effort and self-reliance (supervisor) | 5 | |
Biggest lever: **Execution (45)**. Tell the story of *why* each choice (tasks, defences, attacks, leak definition, sandbox, judge, statistics), linked to the review; keep detailed specs and test plans in appendices.

## Chapter plan and word budget (~10,000)
| Chapter | Words | Content (project evidence in brackets) |
|---|---|---|
| Abstract | (300, not counted) | Question, built guarded app + execution-based study, 2 models x 3 seeds, leakage results, quality caveat |
| 1 Introduction | 900 | Background; RQs/H1/H2; objectives O1-O4 + E1 and how each is carried out; structure of the report with highlights (`claude/00_overview.md`) |
| 2 Literature and technology review | 1,300 | Improvements since Interim Report; Zhao et al. (ACL 2026); LLM tutors, leakage, judges, HumanEval/GSM8K; local small models and Ollama (needs: interim feedback) |
| 3 Execution | 3,700 | Method justification; tutor app design (architecture, input guard, T1-T3, execution guard, sandbox) (`02_architecture.md`); study design (tasks, attempts, attacks, leak definition, v2 pipeline, models, seeds, judge, stats) (`03_decisions.md`, `Study/README.md`); key implementation points; testing strategy briefly (169 + 37 tests, 28 browser checks); deviations from plan |
| 4 Evaluation and discussion | 2,200 | RQ1 GSM8K reproduction; leakage results with paired tests and figures; benign leakage; quality: judge check (0.22) and the 50-reply human sample, stated neutrally and accurately; leak-checker validity; threats to validity (`04_results.md`, `12_report_support.md`) |
| 5 LSEP | 700 | Legal (licences, data protection for the app, HumanEval/GSM8K/model licences), Social (education, over-reliance, equity), Ethical (no participants; bias; credit; honest GenAI use; dataset provenance), Professional (self-reflection, what would be done differently) |
| 6 Conclusions and further work | 700 | Recap; answer to the RQs; limitations as "could have been done differently"; further work (bigger judge, 20 turns, adaptive attackers, more models, classroom pilot with ethics approval) |
Appendices (not counted): functional spec, test summary, full result tables, prompts, attack audit, rubric, rater sheets, ethics decision-tool outcome, GenAI-use statement, links to repo.

## Must-do items found in the instructions
1. **Ethics guide, decision-tool questions 5-7:** for any reused dataset you must show where it came from, that it was ethically collected and that its licence allows your use, **with proof in the final report**. Document HumanEval (MIT, OpenAI), GSM8K (MIT), the Zhao et al. code (MIT) and the Qwen/Llama/Gemma licences in LSEP or an appendix.
2. **Human raters:** the guide treats people "recruited to provide information, data, or perspectives" (e.g. evaluations) as human participants. A second rater could count as that. Keep the single-rater design unless the supervisor/ethics lead agrees, and ask before recruiting anyone. Record the Decision Tool outcome ("Ethics Approval is not required") from the Gradebook.
3. **App with real users is out of scope** without approval (user-testing a prototype requires approval). Say plainly that the app was not tested with students.
4. **Interim report feedback** is needed to write "Improvements since Interim Report"; not yet in the repo.
5. **SDG alignment** line on the front page: decide which SDGs (suggest SDG 4 quality education; confirm with the supervisor).
6. Evaluation chapter must say **to what extent the RQs were answered**: RQ2 (leakage) answered; RQ3 (quality) only indicatively; RQ1 reproduced in direction at reduced scale.
7. Code: prepare the zip and decide public/private for the GitHub link.
8. Demo for supervisor and second marker: script in `13_video_demo_script.md`; media in `media/`.

## Suggested order of work
1. Ask supervisor: second rater, SDGs, interim feedback, GenAI declaration wording. 2. Write Ch3 (largest, evidence all exists). 3. Ch4 from `media/data` and the analysis files. 4. Ch2 update after reading feedback. 5. Ch1, Ch5, Ch6, abstract. 6. Appendices, word count, Turnitin, format check against the marking scheme.
