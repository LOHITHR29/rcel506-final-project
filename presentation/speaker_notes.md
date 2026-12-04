# Final presentation: speaker notes with timings

Lohith Regalla (lr103), RCEL 506. Slot: 8 minutes. Timings assume about 140 spoken words a minute.

## Bug or feature request?  (0:00 to 0:40)

This is a real issue from scikit-learn's tracker, opened this year. It says StandardScaler's partial_fit replaces an existing variance with NaN when a new batch has a feature that's all NaN. Somebody on the maintainer team has to read that and decide where it goes. Is something broken, or is someone asking for new behavior? Here it's broken, so it's a bug, and it should go to the people who fix bugs. My project gives the maintainer a first guess at that label. Remember this issue, because my model got it wrong, and I'll come back to it.

*98 words, about 42 seconds*

## What the app does  (0:40 to 1:10)

The decision here is narrow. The app reads only the title and the description, which is exactly what a maintainer sees when the issue opens. It suggests Bug or Feature Request, and a person keeps it or changes it. It never writes a label to GitHub. It also only knows those two types. About half of scikit-learn's issues are something else, like documentation or CI, and a person still has to route those.

*73 words, about 31 seconds*

## At the midterm, the test set was broken  (1:10 to 2:10)

At the midterm I had a problem I hadn't solved yet. My data was 1,000 closed issues, 500 asked for per label. Each label had its own cap, so the bug pages only reached back to late 2023 while the enhancement pages went back to 2013. When I split by date, the newest 20 percent had 177 bugs and 5 enhancements. You can't test a two-class model on five examples of one class, so I didn't train one. I found this problem myself. On feedback: Professor Edgar told me in Week 2 that my first project idea didn't have a clear practical problem, which is why I moved to issue triage. For the midterm itself, Canvas had no written comments when I checked on October 16, so I'm not presenting any of these fixes as a response to midterm feedback.

*140 words, about 60 seconds*

## The fix: every issue, month by month  (2:10 to 3:20)

Here's the fix. I stopped asking for a fixed number per label. Instead I collected every issue created in each month from January 2024 to October 2026, and checked each month against GitHub's own count. That gave 1,757 issues. I used the repository's label guide: Bug stays Bug, and Enhancement or New Feature both count as a feature request. 907 issues had neither label and 3 had both, so I left them out, which leaves 847. The newest 20 percent now has 119 bugs and 51 feature requests, and that's the repository's real mix. The counts are in the collection audit file, and the notebook has a section that shows the old problem next to the new data.

*118 words, about 51 seconds*

## A fair test: oldest 677 train, newest 170 test  (3:20 to 3:55)

The test runs in time order. The model learns from the oldest 677 issues, up to February 17th, and I test it on the newest 170. The vocabulary comes from training text only. Before training I strip out words like bug and feature, the template headings, and the version dumps, so the model has to work from what the person actually wrote. I checked afterwards: there are no label words left, and no test issue is a copy or near copy of a training issue. I fixed the settings before I looked at the test set.

*96 words, about 41 seconds*

## 150 right, against 119 for the simplest rule  (3:55 to 5:05)

I compare against the simplest rule there is: always say Bug, because most of the training issues are bugs. That rule gets 119 of the 170 right. The model gets 150. It finds 49 feature requests the rule misses, and it sends 18 real bugs to the feature-request queue, so the net gain is 31. Accuracy goes from 70 to 88 percent. Macro F1 weights the two classes equally, and it goes from 0.41 to 0.87; the rule only scores 0.41 because it never finds a single feature request. Both are judged on the same issues, so I used a paired test, and it says a gain this big is very unlikely to be luck in this test period. It doesn't tell us about next year.

*126 words, about 54 seconds*

## 18 real bugs went to the feature queue  (5:05 to 6:15)

Now the cost. The model sent 18 bugs to the feature-request queue, and the StandardScaler issue from my first slide is one of them. These are real problems, like scalers producing NaN statistics. A bug in the feature queue goes through a slower process, so whoever reported it waits longer for a fix, though I didn't measure how much longer. Here's the rule I'd give maintainers. When the model says Bug, it was right 101 times out of 103. When it says Feature Request, it was right 49 times out of 67, so every Feature Request suggestion gets a second look. Sixteen of the 18 mistakes scored between 0.51 and 0.58, barely over a coin flip. A review band could probably catch most of them, but I'd have to set that cutoff on training data. Picking it from the test set would spoil the test.

*145 words, about 62 seconds*

## Try it  (6:15 to 6:50)

The app is live, with tabs to try an issue, see the evaluation and look through the data. If you type in a sparse-matrix bug report, it says Bug, at 61 percent. A request to add sample weights to early stopping comes back as Feature Request, at 76 percent. Those percentages come straight from the model, so please don't read them as confidence. The notebook gives the same numbers for the same text.

*73 words, about 31 seconds*

## Recommendation: a four-week reviewed pilot  (6:50 to 7:35)

So my recommendation is a four-week pilot, with maintainers seeing the suggestion and still deciding. Nothing gets labeled automatically. New issues alternate between showing the suggestion and hiding it, and we measure how many seconds it takes to put the first label on, how often the maintainer changes the suggestion, and how long the bugs the model called feature requests wait for a first reply. Everything outside the two classes keeps its manual route. If reviewer time doesn't go down, or those bugs wait longer, we stop. I haven't measured any time saved yet, so I'm not claiming any.

*99 words, about 42 seconds*

## Check it yourself  (7:35 to 7:50)

Everything I've shown is in one repository: the notebook, the data, the app code and the commands to reproduce it. Thanks. I'm happy to take questions.

*26 words, about 11 seconds*

**Total: 994 words, about 7.1 minutes at 140 words per minute.**
