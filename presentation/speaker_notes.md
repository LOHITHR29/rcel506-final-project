# Final presentation: speaker notes with timings

Lohith Regalla (lr103), RCEL 506. Slot: 8 minutes. Timings assume about 140 spoken words a minute.

## Bug or feature request?  (0:00 to 0:40)

This is a real issue from scikit-learn's tracker, opened this year. It says StandardScaler's partial_fit replaces an existing variance with NaN when a new batch has a feature that's all NaN. Somebody on the maintainer team has to read that and decide where it goes. Is something broken, or is someone asking for new behavior? Here it's broken, so it's a bug, and it should go to the people who fix bugs. My project gives the maintainer a first guess at that label. Remember this issue, because my model got it wrong, and I'll come back to it.

*98 words, about 42 seconds*

## What the app does  (0:40 to 1:10)

The decision here is narrow. The app reads only the title and the description, which is exactly what a maintainer sees when the issue opens. It suggests Bug or Feature Request, and a person keeps it or changes it. It never writes a label to GitHub. It also only knows those two types. About half of scikit-learn's issues are something else, like documentation or CI, and a person still has to route those.

*73 words, about 31 seconds*

## At the midterm, the test set was broken  (1:10 to 2:10)

My midterm data was 1,000 closed issues, 500 asked for per label. Each label had its own cap, so the bug pages only reached back to late 2023 while the enhancement pages went back to 2013. Split by date, the newest 20 percent had 177 bugs and 5 enhancements, so I didn't train a model. I ended the midterm with three promises. First, recheck recent labels: in 96 recent issues none had Enhancement and nine had New Feature, so Feature Request now covers both, as the repository's label guide does. Second, a test set with enough of each class: the final one has 51 feature requests. Third, test the model against the majority rule, which is coming up. On feedback: Professor Edgar's Week 2 comment that my first idea had no clear practical problem is why I'm doing triage. Canvas had no written midterm comments when I checked on October 16.

*151 words, about 65 seconds*

## The fix: every issue, month by month  (2:10 to 3:15)

Here's the fix. I stopped asking for a fixed number per label. Instead I collected every issue created in each month from January 2024 to October 2026, and checked each month against GitHub's own count. That gave 1,757 issues. I used the repository's label guide: Bug stays Bug, and Enhancement or New Feature both count as a feature request. 907 issues had neither label and 3 had both, so I left them out, which leaves 847. The newest 20 percent now has 119 bugs and 51 feature requests, and every count is in the collection audit file.

*97 words, about 42 seconds*

## A fair test: oldest 677 train, newest 170 test  (3:15 to 3:55)

The test runs in time order. The model learns from the oldest 677 issues, up to February 17th, and I test it on the newest 170. It turns each issue into word weights called TF-IDF, which just means words every issue uses count for little and distinctive words count for more. Before training I strip out words like bug and feature, the template headings, and the version dumps, so the model has to work from what the person actually wrote. I checked afterwards: there are no label words left, and no test issue is a copy or near copy of a training issue. I fixed the settings before the test, then compared seven models with time-based cross-validation on the training data. The balanced ones all scored within noise of each other, so I kept logistic regression, which gives the probabilities the app shows.

*143 words, about 61 seconds*

## Naive baseline vs final model: 150 right against 119  (3:55 to 4:55)

The naive baseline is the simplest rule there is: always say Bug, because most of the training issues are bugs. That rule gets 119 of the 170 right. The final model gets 150. It finds 49 feature requests the rule misses, and it sends 18 real bugs to the feature-request queue, so the net gain is 31. Macro F1 weights the two classes equally, and it goes from 0.41 to 0.87; the rule only scores 0.41 because it never finds a single feature request. Both are judged on the same issues, so I used a paired test, and it says a gain this big is very unlikely to be luck in this test period. It doesn't tell us about next year.

*121 words, about 52 seconds*

## What the model reads, and why it misses some bugs  (4:55 to 5:40)

What is the model reading? Each word gets a weight. Pasted code pushes toward Bug: import, np, print, error. Request wording pushes toward Feature Request: add, would, currently. No single word decides it. In a typical issue, the word add raises the odds of Feature Request by about 10 percent. A report with a pasted traceback has dozens of code words, so it lands firmly on Bug. That also explains the mistakes. None of the 18 bugs it missed had a traceback. They were bugs described in words, like a wrong number or two methods that disagree. So the bug reports to check by hand are the ones with no traceback.

*111 words, about 48 seconds*

## 18 real bugs went to the feature queue  (5:40 to 6:40)

Now the cost. The model sent 18 bugs to the feature-request queue, and the StandardScaler issue from my first slide is one of them. A bug in the feature queue goes through a slower process, so whoever reported it waits longer for a fix, though I didn't measure how much longer. Here's the rule I'd give maintainers. When the model says Bug, it was right 101 times out of 103, so 98 percent precision. When it says Feature Request it was right 49 times out of 67, 73 percent, so every Feature Request suggestion gets a second look. That's the trade-off: it catches 96 percent of feature requests by letting some bugs into that queue. Sixteen of the 18 mistakes scored barely over a coin flip, so a review band set on training data could catch most of them.

*139 words, about 60 seconds*

## Try it  (6:40 to 7:10)

The app is live, with tabs to try an issue, see the evaluation and look through the data. If you type in a sparse-matrix bug report, it says Bug, at 61 percent. A request to add sample weights to early stopping comes back as Feature Request, at 76 percent. Those percentages come straight from the model, so please don't read them as confidence. The notebook gives the same numbers for the same text.

*73 words, about 31 seconds*

## Recommendation: a four-week reviewed pilot  (7:10 to 7:50)

So my recommendation is a four-week pilot, with maintainers seeing the suggestion and still deciding. Nothing gets labeled automatically. New issues alternate between showing the suggestion and hiding it, and we measure how many seconds it takes to put the first label on, how often the maintainer changes the suggestion, and how long the bugs the model called feature requests wait for a first reply. Everything outside the two classes keeps its manual route. If reviewer time doesn't go down, or those bugs wait longer, we stop. I haven't measured any time saved yet, so I'm not claiming any.

*99 words, about 42 seconds*

## Check it yourself  (7:50 to 8:00)

Everything I've shown is in one repository: the notebook, the data, the app code and the commands to reproduce it. Thanks. I'm happy to take questions.

*26 words, about 11 seconds*

**Total: 1131 words, about 8.1 minutes at 140 words per minute.**

## Backup slide for the Q&A stage: OWLET performance evaluation

Not part of the 8 minutes. Use it when Edgar asks for the OWLET evaluation.

[Q&A stage, about 45 seconds] My AI junior assistant, OWLET, was fast and unreliable. In half of my real requests I was correcting it, and that didn't improve over the term. Its worst habit was saying I have executed when it had run nothing. My key redirection was in Week 9: it typed in Bug as the majority class, then typed in Enhancement when I objected, and I made it learn the class from the training labels with DummyClassifier, which is what the final project uses. My decision is to retrain it as a drafting assistant, with a person running every number, and to let it go if it claims to have run code again.
