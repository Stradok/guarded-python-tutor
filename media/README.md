# media/ - material for the demo video and presentation

| Path | What |
|---|---|
| `PROMPT_for_claude_code_video.md` | The prompt to give Claude Code to build the video (storyboard, rules, verification). |
| `data/key_facts.md` | The single source of facts and numbers for the video. |
| `data/results_leakage.csv` | Final leakage results (2 models x 4 configurations). |
| `data/results_human_sample.csv` | One-rater, 50-reply quality sample (3-point scale, bootstrap intervals). |
| `data/results_quality_judge_indicative.csv` | Automated-judge scores. Agreement with the human rater was modest (0.22): present as indicative only. |
| `data/analysis_*.md` | Full statistical reports per model. |
| `screenshots/app/` | The real app: login, tour, exercises, failed submit, tutor reply, solved, progress, instructor (captured from a real run with the Qwen2.5-7B model, throwaway account). |
| `screenshots/study/` | The blind human-rating page. |
| `output/` | The finished demo video (`project_demo.mp4`), narration text and captions. |
| `build/`, `Eleven_Labs/` | Video build scripts (paths need editing to rebuild) and the AI-voice narration audio. |
| `figures/` | Study figures (SVG + PNG). The trade-off figure's quality axis is the automated judge (indicative). |

Screenshots were captured by `Tutor_App/scripts/e2e_browser.py` (28/28 checks passed) against a temporary server and database; the demo account is deleted by the test. Nothing here contains secrets.
