# Final presentation: timed speaker notes

Lohith Regalla (lr103), RCEL 506. Slot: 8 minutes. Timing check: words / 140 words per minute.

## Bug or feature request?  (0:00 to 0:40)

Here is a real issue from scikit-learn's tracker this year. The title says StandardScaler partial_fit replaces an existing variance with NaN when a new batch has an all-NaN feature. Someone on the maintainer team has to read that and decide: is something broken, or is someone asking for new behavior? It's broken. It's a bug, and it belongs with the people who fix bugs. My project suggests that first label so the maintainer starts from a guess instead of a blank. Keep this issue in mind, because my model got it wrong, and I'll come back to it.

*98 words, about 42 seconds*

## What the app decides, and what it doesn't  (0:40 to 1:10)

So the decision is narrow. The app reads only the title and description, the same text a maintainer sees when the issue opens. It suggests Bug or Feature Request, and a person accepts or changes it. It never writes a label to GitHub. And it only covers those two types. About half of all scikit-learn issues are something else, like documentation, CI, or questions, and those still need a manual route.

*71 words, about 30 seconds*

## At the midterm, the test set was broken  (1:10 to 2:10)

At the midterm I had a problem I hadn't solved. My data was 1,000 closed issues, 500 requested per label. Because each label had its own cap, the Bug pages only reached back to late 2023, while Enhancement went back to 2013. When I split by time, the newest 20 percent had 177 bugs and 5 enhancements. You can't test a two-class model on five examples of one class, so I didn't train one. I found this myself, in my Week 7 provenance note and my Week 8 log. On feedback: Professor Edgar's early feedback was that my first project idea didn't have a clear practical problem, which is why I switched to issue triage. For the midterm itself, Canvas had no written comments when I checked on October 16, so I'm not presenting any of these fixes as a response to midterm feedback.

*144 words, about 62 seconds*

## The fix: every issue, month by month  (2:10 to 3:20)

Here's the fix. Instead of asking for a fixed number per label, I collected every issue created in each month from January 2024 to October 2026, and checked that the number fetched matched GitHub's count for every month. That's 1,757 issues. I followed the repository's own label guide: Bug maps to Bug, and Enhancement or New Feature map to Feature Request. 907 issues had neither label and 3 had both, so they're excluded. That leaves 847. Now the newest 20 percent has 119 bugs and 51 feature requests, which is the repository's real mix. You can check every count in the collection audit file and in the notebook section called What changed after the midterm.

*115 words, about 49 seconds*

## A fair test: oldest 677 train, newest 170 test  (3:20 to 3:55)

The test is in time order. The model trains on the oldest 677 issues, up to February 17th, and is tested on the newest 170. The vocabulary is learned from training text only. Before training I strip words like bug and feature, the issue-template headings, and the version dumps, so the model has to use what the person actually wrote. I checked: no label words are left, and there are no copies or near-copies across the split. The settings were fixed before I looked at the test set.

*88 words, about 38 seconds*

## Against the simplest rule: 150 right vs 119  (3:55 to 5:05)

The comparison is against the simplest rule there is: always say Bug, because Bug is the majority in the training data. That rule gets 119 of the 170 right. The model gets 150. It finds 49 feature requests the rule misses, and it sends 18 real bugs to the feature-request queue, so the net gain is 31. Accuracy goes from 70 to 88 percent. Macro F1, which weights both classes equally, goes from 0.41 to 0.87. The rule scores 0.41 because it never finds a single feature request. Both are judged on the same issues, so I used a paired test. It says a gain this size is very unlikely to be luck in this test period. It doesn't promise the same gain next year.

*125 words, about 54 seconds*

## The cost: 18 real bugs sent to the feature queue  (5:05 to 6:15)

Now the cost. The model sent 18 bugs to the feature-request queue, and the StandardScaler issue from my first slide is one of them. These aren't cosmetic. They include scalers producing NaN statistics, a wrong best score in RidgeClassifierCV, and thread-based Parallel corrupting warning filters. A bug sitting in the feature queue waits on a slower, discussion-based process, so the user who reported a wrong number waits longer. I didn't measure that delay. Here's the practical rule: when the model says Bug, it was right 101 of 103 times. When it says Feature Request, it was right 49 of 67 times. So a maintainer should double-check every Feature Request suggestion. Sixteen of the 18 mistakes had scores between 0.51 and 0.58, barely past a coin flip. A review band could catch most of them, but that cutoff has to be set on training data first. I won't pick it from the test set.

*153 words, about 66 seconds*

## Try it  (6:15 to 6:50)

The app is live. It has three tabs: try an issue, the evaluation, and the data. This morning I typed in a sparse matrix bug report and got Bug, at 61 percent. A request to add sample weights to early stopping got Feature Request, at 76 percent. Those scores are model outputs, not calibrated confidence. The same inputs give the same numbers in the notebook.

*65 words, about 28 seconds*

## Recommendation: a reviewed pilot, not auto-labeling  (6:50 to 7:35)

My recommendation: don't turn on automatic labels. Run a four-week pilot where maintainers see the suggestion and still decide. Alternate new issues between with-suggestion and without, and measure three things: seconds from opening an issue to the first label, how often the maintainer changes the suggestion, and how long bugs the model called Feature Request wait for a first response. Keep the manual route for everything outside the two classes. If the suggestion doesn't save reviewer time, or misrouted bugs wait longer, stop. I haven't measured any time saved yet, so I'm not claiming any.

*95 words, about 41 seconds*

## Check it yourself  (7:35 to 7:50)

Everything I've shown is in one repository: the notebook, the data, the app code, and the reproduction commands. Thank you. I'm happy to take questions.

*25 words, about 11 seconds*

**Total: 979 words, about 7.0 minutes at 140 words per minute.**
