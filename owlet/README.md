# OWLET evaluation: how the numbers were made

`OWLET_evaluation_lr103.pdf` is the one-page report. Every number in it comes from `owlet_metrics.py`.

| File | Contents |
| --- | --- |
| `owlet_metrics.py` | Reads the exports, merges repeated captures, counts, draws the chart and builds the PDF |
| `manifest.json` | Which export files belong to which week, and why |
| `turn_coding.csv` | My coding of student turns as `setup`, `non_project` or `correction`, with a short reason for each. Turns not listed are ordinary requests |
| `owlet_metrics.json` | The counts, per week and in total |
| `owlet_chart.png`, `owlet_replies_chart.png` | The two charts used in the PDF: corrections by week, and OWLET replies with placeholders or execution claims by week |

The conversation exports themselves are private and are not in this repository. `.gitignore` keeps them out.

## Definitions

A session is the OWLET conversation for one of the eight weeks (1, 2, 3, 5, 8, 9, 11, 13). The bookmarklet often saved the same session several times, so I merged the copies and kept one record per turn number and speaker. That takes 419 captured records down to 169 messages.

A substantive student turn is any message of mine other than a greeting, a name/ID/week line, a session-type line or a question about the bookmarklet. There are 68 of them out of 81.

A correction is a substantive turn in which I point out an error, an unsupported claim or an overreach in OWLET's previous reply and ask for it to be fixed. I counted 34. This is a judgment call, so every one is listed in `turn_coding.csv` with the reason.

A placeholder reply is an OWLET reply containing text such as "skipping the rest of these steps", "doing the minimum required", "hardcoded for now" or "copy pasted from previous template". There are 24 out of 88.

An execution claim is an OWLET reply containing "I have executed". There are 24. OWLET cannot run code in these sessions. In Weeks 11 and 13 it often adds that nothing was actually run, so this number counts the phrase; it is not a count of proven false claims.

## Week mapping

Week 2 is the 14 September session where the project changed to issue triage. I typed "week01" at the start of that session by mistake; it is filed as Week 2 because the 8 September session is Week 1.

Week 5 had a second session (30 September to 4 October) that survives only as partial captures, so it is left out.

The counts come from my local copies of the exports. I could not open the shared Drive folder of exports from the Google account used for this check, so the copies were not compared byte for byte with the ones submitted there.

## Reproduce

```bash
.venv/bin/python owlet/owlet_metrics.py --exports /path/to/folder/with/exports
```

## How the report was made with Python and an LLM

1. Python (`owlet_metrics.py`) loads the eight sessions listed in `manifest.json`, merges repeated captures, and counts messages per week. It finds placeholder replies and "I have executed" replies by exact phrase matching, so those two counts involve no judgment.
2. An LLM read every student turn and proposed which ones were corrections of OWLET, with a one-line reason for each. Every proposal was checked against the transcript before it went into `turn_coding.csv`. The script reads that file and refuses to run if a coded turn is missing from the exports.
3. The LLM drafted the wording of the report from the counts and the transcripts. The session counts in the PDF are filled in by the script. The Week 9 class counts (414/312 and 177/5) are quoted from that session, and the script recomputes the Week 9 accuracy and macro F1 from them.
4. The script draws both charts and writes the one-page PDF, so rerunning it on the same exports reproduces the report exactly.

The LLM also helped prepare the other final materials: the added notebook checks, the slides, the rehearsal guide and the README.

Within the sessions themselves, an AI assistant helped draft my Week 11 messages to OWLET, and in Week 13 an assistant relayed my instructions. Both sessions say so in their opening turns. The evaluation in the PDF is about OWLET only.
