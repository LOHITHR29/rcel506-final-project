"""Build the eight-minute final presentation (PowerPoint) and its speaker-notes file."""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path(__file__).parent
FIG = HERE / "figures"
INK, MUTED, BLUE, ORANGE, PANEL = (RGBColor(0x19, 0x19, 0x19), RGBColor(0x5f, 0x63, 0x68),
                                   RGBColor(0x25, 0x7d, 0xe0), RGBColor(0xc8, 0x4f, 0x12), RGBColor(0xf3, 0xf5, 0xf8))
APP = "https://scikit-learn-issue-triage-lr103.streamlit.app/"
REPO = "https://github.com/LOHITHR29/rcel506-final-project"
FONT = "Arial"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
OPS = {}  # slide id -> drawing operations, replayed by render_pdf() so the PDF matches the PowerPoint layout


def record(slide, *op):
    OPS.setdefault(slide.slide_id, []).append(op)


def text(slide, x, y, w, h, lines, size=20, color=INK, bold=False, align=PP_ALIGN.LEFT, gap=6):
    record(slide, "text", x, y, w, h, lines, size, color, bold, align, gap)
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines if isinstance(lines, list) else [lines]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        runs = line if isinstance(line, list) else [(line, {})]
        for part, style in runs:
            r = p.add_run()
            r.text = part
            r.font.name = FONT
            r.font.size = Pt(style.get("size", size))
            r.font.bold = style.get("bold", bold)
            r.font.color.rgb = style.get("color", color)
        p.alignment = align
        p.space_after = Pt(gap)
    return box


def panel(slide, x, y, w, h, fill=PANEL):
    record(slide, "panel", x, y, w, h, fill)
    shape = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def pic(slide, name, x, y, w=None, h=None):
    from PIL import Image
    iw, ih = Image.open(FIG / name).size
    w = w if w is not None else h * iw / ih
    h = h if h is not None else w * ih / iw
    record(slide, "image", x, y, w, h, FIG / name)
    slide.shapes.add_picture(str(FIG / name), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def slide(title, timing, notes, kicker=None):
    s = prs.slides.add_slide(BLANK)
    if kicker:
        text(s, 0.6, 0.35, 12, 0.4, kicker, size=14, color=BLUE, bold=True)
    text(s, 0.6, 0.65, 12.1, 1.0, title, size=32, bold=True)
    text(s, 11.2, 7.0, 1.9, 0.35, timing, size=11, color=MUTED, align=PP_ALIGN.RIGHT)
    s.notes_slide.notes_text_frame.text = f"[{timing}]\n{notes}"
    return s


def bullets(s, x, y, w, items, size=19, h=4.8):
    return text(s, x, y, w, h, [[("•  ", {"color": BLUE, "bold": True, "size": size}), (i, {"size": size})] if isinstance(i, str)
                                 else [("•  ", {"color": BLUE, "bold": True, "size": size})] + i for i in items], gap=10)


SLIDES = []

# 1. The issue a maintainer has to route
n1 = ("This is a real issue from scikit-learn's tracker, opened this year. It says StandardScaler's partial_fit replaces "
      "an existing variance with NaN when a new batch has a feature that's all NaN. Somebody on the maintainer team has to "
      "read that and decide where it goes. Is something broken, or is someone asking for new behavior? Here it's broken, so "
      "it's a bug, and it should go to the people who fix bugs. My project gives the maintainer a first guess at that label. "
      "Remember this issue, because my model got it wrong, and I'll come back to it.")
s = slide("Bug or feature request?", "0:00 to 0:40", n1, kicker="GitHub Issue Triage Assistant  |  Lohith Regalla (lr103)  |  RCEL 506")
panel(s, 0.6, 1.9, 12.1, 2.9)
text(s, 0.9, 2.1, 11.6, 0.5, "scikit-learn issue #35070, opened in 2026", size=14, color=MUTED)
text(s, 0.9, 2.55, 11.6, 1.0, "StandardScaler.partial_fit replaces an existing variance with NaN when a new dense batch has an all-NaN feature",
     size=24, bold=True)
text(s, 0.9, 3.75, 11.6, 0.9, "A maintainer has to pick a queue: Bug if something is broken, Feature Request if someone wants new "
     "behavior. The app suggests one, and the maintainer makes the call.", size=18, color=MUTED)
text(s, 0.6, 5.3, 12, 1.2, "The intended users are scikit-learn maintainers who do the first pass on new issues.", size=20)
SLIDES.append(("Bug or feature request?", "0:00 to 0:40", n1))

# 2. The decision the app supports
n2 = ("The decision here is narrow. The app reads only the title and the description, which is exactly what a maintainer "
      "sees when the issue opens. It suggests Bug or Feature Request, and a person keeps it or changes it. It never writes a "
      "label to GitHub. It also only knows those two types. About half of scikit-learn's issues are something else, like "
      "documentation or CI, and a person still has to route those.")
s = slide("What the app does", "0:40 to 1:10", n2)
bullets(s, 0.6, 1.8, 12, [
    "It reads only the title and description of a new issue",
    "It suggests Bug or Feature Request to a maintainer",
    "The maintainer keeps or changes the suggestion, and nothing is written to GitHub",
    "Documentation, CI, questions and other types are outside its scope. That is about half of all issues, and a person still routes them",
], size=23)
SLIDES.append(("What the app does", "0:40 to 1:10", n2))

# 3. Midterm problem and what I promised
n3 = ("My midterm data was 1,000 closed issues, 500 asked for per label. Each label had its own cap, so the bug pages only "
      "reached back to late 2023 while the enhancement pages went back to 2013. Split by date, the newest 20 percent had 177 "
      "bugs and 5 enhancements, so I didn't train a model. I ended the midterm with three promises. First, recheck recent "
      "labels: in 96 recent issues none had Enhancement and nine had New Feature, so Feature Request now covers both, as the "
      "repository's label guide does. Second, a test set with enough of each class: the final one has 51 feature requests. "
      "Third, test the model against the majority rule, which is coming up. On feedback: Professor Edgar's Week 2 comment "
      "that my first idea had no clear practical problem is why I'm doing triage. Canvas had no written midterm comments "
      "when I checked on October 16.")
s = slide("At the midterm, the test set was broken", "1:10 to 2:10", n3, kicker="What changed since Week 7")
bullets(s, 0.6, 1.75, 6.4, [
    "908 closed issues, fetched as 500 per label",
    "Bug pages went back to October 2023, Enhancement pages to 2013",
    "The newest 20% had 177 Bug and 5 Enhancement, too few to test, so I trained no model",
], size=18, h=2.8)
text(s, 0.6, 4.65, 6.4, 2.2, [
    [("Feedback", {"bold": True, "size": 15})],
    "Professor Edgar, Week 2: my first idea had no clear practical problem, so I moved to issue triage.",
    "Midterm: no written comments in Canvas when checked on 16 October. I found the 177-to-5 problem myself (Week 7 provenance note, Week 8 log).",
], size=14, gap=6)
panel(s, 7.3, 1.8, 5.4, 4.9)
text(s, 7.55, 1.95, 5.0, 4.7, [
    [("What I promised at the midterm, and what happened", {"bold": True, "size": 16})],
    [("1. Recheck recent labels. ", {"bold": True, "size": 14}), ("96 recent issues had 0 Enhancement and 9 New Feature, so Feature Request now covers both, as in the repository's label guide.", {"size": 14})],
    [("2. Require a credible test set. ", {"bold": True, "size": 14}), ("The final test has 170 issues, 51 of them feature requests.", {"size": 14})],
    [("3. Then test TF-IDF + logistic regression against the majority rule. ", {"bold": True, "size": 14}), ("Done on slide 6.", {"size": 14})],
], gap=10)
SLIDES.append(("At the midterm, the test set was broken", "1:10 to 2:10", n3))

# 4. The dataset correction
n4 = ("Here's the fix. I stopped asking for a fixed number per label. Instead I collected every issue created in each month "
      "from January 2024 to October 2026, and checked each month against GitHub's own count. That "
      "gave 1,757 issues. I used the repository's label guide: Bug stays Bug, and Enhancement or New Feature both count as a "
      "feature request. 907 issues had neither label and 3 had both, so I left them out, which leaves 847. The newest 20 "
      "percent now has 119 bugs and 51 feature requests, and every count is in the collection audit file.")
s = slide("The fix: every issue, month by month", "2:10 to 3:15", n4)
pic(s, "coverage.png", 0.5, 1.65, w=6.3)
pic(s, "midterm_vs_final_test.png", 6.9, 1.65, w=6.0)
text(s, 0.6, 4.75, 6.2, 2.2, [
    "Every issue created from January 2024 to October 2026, with the fetched count checked against GitHub's count for each month",
    "Bug stays Bug; Enhancement and New Feature become Feature Request, as in the repository's label guide",
    "847 issues are used: 568 Bug and 279 Feature Request",
], size=15, gap=6)
text(s, 6.9, 5.0, 6.0, 1.5, "You can check the counts in data/collection_audit.json and in the notebook section "
     "\"What changed after the midterm\".", size=15)
SLIDES.append(("The fix: every issue, month by month", "2:10 to 3:15", n4))

# 5. Test design
n5 = ("The test runs in time order. The model learns from the oldest 677 issues, up to February 17th, and I test it on the "
      "newest 170. It turns each issue into word weights called TF-IDF, which just means words every issue uses count "
      "for little and distinctive words count for more. Before training I strip out words like bug and feature, "
      "the template headings, and the version dumps, so the model has to work from what the person actually wrote. I checked "
      "afterwards: there are no label words left, and no test issue is a copy or near copy of a training issue. I fixed the "
      "settings before the test, then compared seven models with time-based cross-validation on the training data. The "
      "balanced ones all scored within noise of each other, so I kept logistic regression, which gives the probabilities the "
      "app shows.")
s = slide("A fair test: oldest 677 train, newest 170 test", "3:15 to 3:55", n5)
bullets(s, 0.6, 1.8, 12, [
    "Training uses the oldest 677 issues, up to 17 February 2026; testing uses the newest 170, from 18 February",
    "Before training, label words, template headings and version dumps are removed, and only the title and body are used",
    "Words are weighted with TF-IDF: words that appear in almost every issue count for little, distinctive words count for more. The weights are learned from training text only",
    "No label words are left, and no test issue is an exact or near copy of a training issue (highest similarity 0.69)",
    "Seven models compared with 5-fold time-based cross-validation on training data. The balanced linear models were all within noise (0.87 to 0.90 macro F1), so the declared logistic regression was kept",
], size=21)
SLIDES.append(("A fair test: oldest 677 train, newest 170 test", "3:15 to 3:55", n5))

# 6. Baseline vs model
n6 = ("The naive baseline is the simplest rule there is: always say Bug, because most of the training issues are bugs. That rule "
      "gets 119 of the 170 right. The final model gets 150. It finds 49 feature requests the rule misses, and it sends 18 real bugs "
      "to the feature-request queue, so the net gain is 31. Macro F1 weights the two "
      "classes equally, and it goes from 0.41 to 0.87; the rule only scores 0.41 because it never finds a single feature "
      "request. Both are judged on the same issues, so I used a paired test, and it says a gain this big is very unlikely to "
      "be luck in this test period. It doesn't tell us about next year.")
s = slide("Naive baseline vs final model: 150 right against 119", "3:55 to 4:55", n6)
pic(s, "baseline_vs_model.png", 0.5, 1.65, w=7.0)
rows = [("", "Baseline", "Final model"), ("Accuracy", "0.700", "0.882"), ("Macro F1", "0.412", "0.870"),
        ("Feature requests found", "0 of 51", "49 of 51"), ("Bugs kept as Bug", "119 of 119", "101 of 119")]
record(s, "table", 7.8, 1.8, 5.0, 2.4, rows)
tbl = s.shapes.add_table(len(rows), 3, Inches(7.8), Inches(1.8), Inches(5.0), Inches(2.4)).table
tbl.columns[0].width, tbl.columns[1].width, tbl.columns[2].width = Inches(2.4), Inches(1.3), Inches(1.3)
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = val
        para = cell.text_frame.paragraphs[0]
        cell.fill.solid()
        cell.fill.fore_color.rgb = PANEL if r % 2 == 0 else RGBColor(0xff, 0xff, 0xff)
        if not val:
            continue
        para.runs[0].font.size = Pt(13)
        para.runs[0].font.name = FONT
        para.runs[0].font.bold = r == 0 or c == 0
        para.runs[0].font.color.rgb = INK
text(s, 0.6, 4.75, 12.2, 2.2, [
    "The model finds 49 feature requests the rule misses and sends 18 bugs to the wrong queue, a net gain of 31 correct first suggestions.",
    "On the same 170 issues, the exact McNemar test gives p = 0.0002, and the 95% bootstrap range for the accuracy gain is 9 to 28 points.",
    "The rule's answer, Bug, is learned from the training labels with DummyClassifier.",
], size=16, gap=8)
SLIDES.append(("Naive baseline vs final model: 150 right against 119", "3:55 to 4:55", n6))

# 7. What the model reads
n6b = ("What is the model reading? Each word gets a weight. Pasted code pushes toward Bug: import, np, print, "
       "error. Request wording pushes toward Feature Request: add, would, currently. No single word decides it. In a typical "
       "issue, the word add raises the odds of Feature Request by about 10 percent. A report with a pasted traceback has "
       "dozens of code words, so it lands firmly on Bug. That also explains the mistakes. None of the 18 bugs it missed had a "
       "traceback. They were bugs described in words, like a wrong number or two methods that disagree. So the bug reports "
       "to check by hand are the ones with no traceback.")
s = slide("What the model reads, and why it misses some bugs", "4:55 to 5:40", n6b)
pic(s, "coefficients.png", 0.5, 1.5, h=5.3)
bullets(s, 7.2, 1.7, 5.7, [
    "Pasted code and error output push toward Bug; request wording pushes toward Feature Request",
    "Each word is a small push. In a typical issue, \"add\" raises the odds of Feature Request by about 10%",
    "None of the 18 missed bugs had a traceback, against 33 of the 101 bugs it got right",
    "The bugs it misses are wrong results described in words. Those are the reports to check by hand",
], size=18, h=5.2)
SLIDES.append(("What the model reads, and why it misses some bugs", "4:55 to 5:40", n6b))

# 8. The cost of a misrouted bug
n7 = ("Now the cost. The model sent 18 bugs to the feature-request queue, and the StandardScaler issue from my first slide "
      "is one of them. A bug in the feature queue goes "
      "through a slower process, so whoever reported it waits longer for a fix, though I didn't measure how much longer. "
      "Here's the rule I'd give maintainers. When the model says Bug, it was right 101 times out of 103, so 98 percent "
      "precision. When it says Feature Request it was right 49 times out of 67, 73 percent, so every Feature Request "
      "suggestion gets a second look. That's the trade-off: it catches 96 percent of feature requests by letting some bugs "
      "into that queue. Sixteen of the 18 mistakes scored barely over a coin flip, so a review band set on training data "
      "could catch most of them.")
s = slide("18 real bugs went to the feature queue", "5:40 to 6:40", n7)
pic(s, "confusion_matrix.png", 0.5, 1.55, h=5.0)
bullets(s, 6.9, 1.7, 6.0, [
    "One of them is #35070 from slide 1. Others include NaN statistics in scalers, a wrong best_score_ in RidgeClassifierCV and corrupted warning filters",
    "A bug in the feature queue waits on a slower process. I did not measure the delay",
    "A Bug suggestion was right 101 times out of 103 (precision 98%). It caught 101 of 119 bugs (recall 85%)",
    "A Feature Request suggestion was right 49 times out of 67 (precision 73%), so a person checks every one. It caught 49 of 51 (recall 96%)",
    "16 of the 18 scored between 0.51 and 0.58. A review band could catch them, but its cutoff has to be set on training data",
], size=17, h=5.2)
SLIDES.append(("18 real bugs went to the feature queue", "5:40 to 6:40", n7))

# 8. Working app
n8 = ("The app is live, with tabs to try an issue, see the evaluation and look through the data. If you type in a sparse-matrix bug report, it says Bug, at 61 percent. A request to add sample weights to early "
      "stopping comes back as Feature Request, at 76 percent. Those percentages come straight from the model, so please "
      "don't read them as confidence. The notebook gives the same numbers for the same text.")
s = slide("Try it", "6:40 to 7:10", n8)
panel(s, 0.6, 1.8, 12.1, 1.2)
text(s, 0.9, 2.05, 11.6, 0.8, APP, size=26, bold=True, color=BLUE)
bullets(s, 0.6, 3.3, 12, [
    "A sparse-matrix StandardScaler crash report came back as Bug (60.9%)",
    "A request for sample_weight in early-stopping scores came back as Feature Request (76.0%)",
    "Both were typed into the public URL on 3 December 2026, and the notebook gives the same scores",
    "The percentages come straight from the model and are not calibrated",
], size=21)
SLIDES.append(("Try it", "6:40 to 7:10", n8))

# 9. Recommendation
n9 = ("So my recommendation is a four-week pilot, with maintainers seeing the suggestion and still deciding. Nothing gets "
      "labeled automatically. New issues alternate between showing the suggestion and hiding it, and we measure how many "
      "seconds it takes to put the first label on, how often the maintainer changes the suggestion, and how long the bugs "
      "the model called feature requests wait for a first reply. Everything outside the two classes keeps its manual route. "
      "If reviewer time doesn't go down, or those bugs wait longer, we stop. I haven't measured any time saved yet, so I'm "
      "not claiming any.")
s = slide("Recommendation: a four-week reviewed pilot", "7:10 to 7:50", n9)
bullets(s, 0.6, 1.8, 12, [
    "Maintainers see the suggestion and still decide; labels stay manual",
    "New issues alternate between showing the suggestion and hiding it",
    "Measure seconds to first label, how often the suggestion is changed, and how long bugs suggested as Feature Request wait for a reply",
    "Documentation, CI and other types keep their manual route",
    "Stop if reviewer time doesn't fall or those bugs wait longer. No time savings are claimed today",
], size=21)
SLIDES.append(("Recommendation: a four-week reviewed pilot", "7:10 to 7:50", n9))

# 10. Verify
n10 = ("Everything I've shown is in one repository: the notebook, the data, the app code and the commands to reproduce it. "
       "Thanks. I'm happy to take questions.")
s = slide("Check it yourself", "7:50 to 8:00", n10)
text(s, 0.6, 1.9, 12, 3.8, [
    [("Repository: ", {"bold": True}), (REPO, {"color": BLUE})],
    [("Notebook: ", {"bold": True}), ("issue_triage_full_pipeline_lr103.ipynb (runs in Colab)", {})],
    [("Data and audit: ", {"bold": True}), ("data/collection_audit.json", {})],
    [("App: ", {"bold": True}), (APP, {"color": BLUE})],
], size=20, gap=14)
SLIDES.append(("Check it yourself", "7:50 to 8:00", n10))

# 12. Backup slide for the Q&A stage: OWLET evaluation
n12 = ("[Q&A stage, about 45 seconds] My AI junior assistant, OWLET, was fast and unreliable. In half of my real requests I "
       "was correcting it, and that didn't improve over the term. Its worst habit was saying I have executed when it had "
       "run nothing. My key redirection was in Week 9: it typed in Bug as the majority class, then typed in Enhancement when "
       "I objected, and I made it learn the class from the training labels with DummyClassifier, which is what the final "
       "project uses. My decision is to retrain it as a drafting assistant, with a person running every number, and to let "
       "it go if it claims to have run code again.")
s = slide("Backup: OWLET performance evaluation", "Q&A", n12, kicker="For the exit interview")
pic(s, "owlet_corrections.png", 0.6, 1.55, w=5.6)
pic(s, "owlet_replies.png", 6.9, 1.55, w=5.6)
text(s, 0.6, 5.3, 12.2, 1.9, [
    "In 34 of 68 real requests I was correcting OWLET. 24 of its 88 replies said \"I have executed\" with no way to run code.",
    "Redirection, Week 9: it typed in the majority class twice; I required it to come from y_train (DummyClassifier).",
    [("Decision: retrain ", {"bold": True}), ("as a drafting assistant with every number checked by a person; let it go if it claims to have run code again.", {})],
], size=15, gap=6)

prs.save(HERE / "final_presentation_lr103.pptx")


def render_pdf(path):
    """Replay the recorded layout with reportlab (same coordinates, Helvetica in place of Arial)."""
    from xml.sax.saxutils import escape

    from reportlab.lib.colors import HexColor
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfgen import canvas
    from reportlab.platypus import Frame, Paragraph

    W, H = 13.333 * 72, 7.5 * 72
    c = canvas.Canvas(str(path), pagesize=(W, H))
    c.setTitle("Final presentation - Lohith Regalla (lr103)")
    c.setAuthor("Lohith Regalla")
    overflow = []
    hexof = lambda rgb: "#" + str(rgb)  # noqa: E731
    for n, sl in enumerate(prs.slides, 1):
        for op in OPS[sl.slide_id]:
            kind, x, y, w, h = op[:5]
            X, Y, Wd, Ht = x * 72, H - (y + h) * 72, w * 72, h * 72
            if kind == "panel":
                c.setFillColor(HexColor(hexof(op[5])))
                c.rect(X, Y, Wd, Ht, stroke=0, fill=1)
            elif kind == "image":
                c.drawImage(str(op[5]), X, Y, Wd, Ht)
            elif kind == "table":
                rows = op[5]
                rh = Ht / len(rows)
                cw = [Wd * 0.48, Wd * 0.26, Wd * 0.26]
                for r, row in enumerate(rows):
                    c.setFillColor(HexColor("#f3f5f8" if r % 2 == 0 else "#ffffff"))
                    c.rect(X, Y + Ht - (r + 1) * rh, Wd, rh, stroke=0, fill=1)
                    cx = X
                    for k, val in enumerate(row):
                        c.setFillColor(HexColor("#191919"))
                        c.setFont("Helvetica-Bold" if r == 0 or k == 0 else "Helvetica", 13)
                        c.drawString(cx + 7, Y + Ht - (r + 1) * rh + rh / 2 - 5, val)
                        cx += cw[k]
            elif kind == "text":
                lines, size, color, bold, align, gap = op[5:]
                paras = []
                for line in (lines if isinstance(lines, list) else [lines]):
                    runs = line if isinstance(line, list) else [(line, {})]
                    first = max(st.get("size", size) for _, st in runs)
                    html = "".join(
                        f'<font name="{"Helvetica-Bold" if st.get("bold", bold) else "Helvetica"}" '
                        f'size="{st.get("size", size)}" color="{hexof(st.get("color", color))}">{escape(part)}</font>'
                        for part, st in runs)
                    style = ParagraphStyle("p", fontName="Helvetica", fontSize=first, leading=first * 1.2, spaceAfter=gap,
                                           alignment={PP_ALIGN.RIGHT: 2, PP_ALIGN.CENTER: 1}.get(align, 0))
                    paras.append(Paragraph(html, style))
                frame = Frame(X, Y, Wd, Ht, leftPadding=7.2, rightPadding=7.2, topPadding=3.6, bottomPadding=0)
                frame.addFromList(paras, c)
                if paras:
                    overflow.append((n, str(lines)[:70]))
        c.showPage()
    c.save()
    return overflow


problems = render_pdf(HERE / "final_presentation_lr103.pdf")
print("text boxes that overflow their area:", problems or "none")


# Speaker notes file with a word-count timing check at a conversational 140 words per minute.
lines = ["# Final presentation: speaker notes with timings", "",
         "Lohith Regalla (lr103), RCEL 506. Slot: 8 minutes. Timings assume about 140 spoken words a minute.", ""]
total = 0
for title, timing, note in SLIDES:
    words = len(note.split())
    total += words
    lines += [f"## {title}  ({timing})", "", note, "", f"*{words} words, about {words / 140 * 60:.0f} seconds*", ""]
lines += [f"**Total: {total} words, about {total / 140:.1f} minutes at 140 words per minute.**", ""]
lines += ["## Backup slide for the Q&A stage: OWLET performance evaluation", "",
          "Not part of the 8 minutes. Use it when Edgar asks for the OWLET evaluation.", "", n12, ""]
(HERE / "speaker_notes.md").write_text("\n".join(lines))
print("words", total, "minutes", round(total / 140, 2))
for title, timing, note in SLIDES:
    print(f"{timing:14s} {len(note.split()):4d} words  {title}")
