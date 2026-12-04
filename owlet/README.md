# OWLET evaluation: how the numbers were produced

`OWLET_evaluation_lr103.pdf` is the one-page report. Everything in it comes from `owlet_metrics.py`.

## Files

| File | What it is |
| --- | --- |
| `owlet_metrics.py` | Reads the exports, merges repeated captures, counts, draws the chart, builds the PDF |
| `manifest.json` | Which export files belong to which week, and why |
| `turn_coding.csv` | Hand coding of student turns: `setup`, `non_project`, or `correction`, with a short reason. Uncoded turns are ordinary instructions |
| `owlet_metrics.json` | Aggregate counts only (per week and total) |
| `owlet_chart.png` | The chart in the PDF |

The raw conversation exports are **private and not in this repository**. `.gitignore` blocks them.

## Definitions

- **Session:** one OWLET conversation for one listed week (1, 2, 3, 5, 8, 9, 11, 13), after merging repeated export captures.
- **Message:** one unique (turn number, role) record in a session. The bookmarklet often saved the same session several times; 419 captured records reduce to 169 unique messages.
- **Substantive student turn:** a student message other than a greeting, name/ID/week line, session-type line, or bookmarklet help (68 of 81).
- **Correction:** a substantive student turn that points out an error, unsupported claim or overreach in OWLET's previous reply and asks for a fix (34 of 68). This is a judgment call; each one is listed with its reason in `turn_coding.csv`.
- **Low-effort marker:** an OWLET reply containing a placeholder such as "skipping the rest of these steps", "doing the minimum required", "hardcoded for now" or "copy pasted from previous template" (24 of 88 replies).
- **Execution claim:** an OWLET reply containing "I have executed" (24 of 88). OWLET cannot run code in these sessions. In Weeks 11 and 13 it often adds that nothing was run, so this counts the phrase, not proven false claims.

## Notes on the week mapping

- Week 2 is the 14 September session in which the project switched to issue triage. At the start of that session I typed "week01"; it is assigned to Week 2 by date because the 8 September session is Week 1.
- Week 5 had a second session (30 September to 4 October) that exists only as partial captures. It is not counted.
- These counts were made from local copies of the exports. The shared Drive folder of exports was not accessible from the account used for this check, so the files could not be compared byte-for-byte with the copies submitted there.

## Reproduce

```bash
.venv/bin/python owlet/owlet_metrics.py --exports /path/to/folder/with/exports
```

## Where an LLM assisted

Claude (Anthropic) wrote `owlet_metrics.py`, drafted `manifest.json`, the turn coding and the report text, and checked the counts against the exports. The coding and the wording were reviewed against the transcripts, but the correction labels remain judgments and should be read with `turn_coding.csv`. Within the sessions themselves, Week 11 turns were written with ChatGPT's help and Week 13 turns were relayed by Claude, as those sessions state.
