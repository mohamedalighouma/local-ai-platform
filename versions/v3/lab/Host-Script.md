# The Quote Was Real. Why Did My Kubernetes App Keep the Old Value?

**Mohamed Ali Ghouma | DevOps Engineer**  
Target edit 8 minutes 45 seconds. Speak conversationally and leave space to read the terminal. Cut pauses if the demonstration runs faster.

**Alternative title**  
Debug a Wrong Citation in Python with a Kubernetes ConfigMap

**Cover**  
“WRONG PAGE?” over a blue app tile facing a coral ConfigMap. Byte holds a magnifier over the word env. Test the cover at phone size.

**Production note**  
The italic lines direct the camera. Read the other paragraphs in your own voice. Show a “Synthetic example · Python retrieval only” label before the first command. Keep enough room under the terminal for subtitles. Recheck the two official references in the README before filming.

## 00:00–00:24 | The clue

*Play the supplied silent clip full-screen under these four lines. Cut on the four scene changes.*

**00:00** The ConfigMap says coral. My app still says blue. Would you wait?

**00:05** Page one wins with seven matching words. It says a volume eventually gets the change.

**00:11** Look at that little field. Our Pod gets the color through an environment variable.

**00:16** Page two explains why the process still sees blue. Let’s see how a search tool missed it.

## 00:24–01:16 | Put the viewer in charge

*Show your face briefly, then open the runbook in a clean terminal. Run `python -B runbook.py pages`. Pause on each page. Keep page numbers visible.*

I’m Mohamed Ali Ghouma. Imagine someone puts a document assistant in your on-call channel. You ask it why the store still has the old color. It gives you a quote and a page number. You check the page. Every word is there. What else do you need to check?

We’ll build the part that chooses evidence before any AI writes an answer. We can test that part in Python without a model or a live Kubernetes cluster.

Here’s the whole manual. I wrote three sample pages. Page one deals with a directory mount. Two covers an environment variable. Page three is the exception that catches people who recognize the word “file” and stop reading.

## 01:16–02:13 | Why a genuine quote can fail

*Run `python -B runbook.py B`. Crop to the top of the output. Reveal the keyword result first. Put a cursor under “env” and then the seven terms.*

In case B, someone has already checked the Pod configuration. We know the app uses an environment variable. Both versions of our search tool receive that information. Watch what happens to it.

The first version breaks the question into words. It adds the mode and the topic, removes a few common words, then counts how many distinct terms occur on each page.

Page one scores seven. Page two scores four. Here’s the awkward part. Page two gets credit for matching “env”, but so many ordinary words match page one that it wins anyway.

Let’s check the citation. Exact page text, true. Context matches, false. We could copy this paragraph perfectly into an answer and still give the person on call a bad reason to wait.

## 02:13–03:16 | Follow the color

*Sketch two paths on paper. Use a blue pen for the value already in memory and coral for a change. Open the two Kubernetes references, with tabs cleared of private content.*

Take the first path. The Pod mounts the whole ConfigMap as a directory. After an edit, the projected files can change after a delay. If the application opens that file again, it can read the new value. If it only read the file once when it started, the file can turn coral while the app stays blue.

Now take the second path. The Pod starts a container with a value from the ConfigMap in its environment. The process is already running. Changing the ConfigMap does not rewrite that process’s environment.

A replacement Pod can start with the updated color. If old and new Pods coexist, two requests might even give you two different colors. You’d want to check which replica handled each one. We won’t change a deployment to test that today.

## 03:16–04:20 | Turn one word into a condition

*Show `pages.json` beside `cases.json`. Move to `scoped` and `pick` in `runbook.py`. Reveal the lower half of case B.*

Let’s make a small change. We can count matching words and still ask which pages can answer this question at all.

Each page has two labels I supplied by hand. Mode tells us how the workload consumes the setting. Topic tells us what the passage actually covers. Our request needs both “env” and “update”.

The quote has to belong to the cited page, with the entire condition included. If just one page fits, return it. If two pages compete, or no page fits, stop and ask for review.

Now page two gets through. We could use a simple dictionary for a manual this small. That’s actually a useful design check. Before adding an AI service, ask whether one field you already know can remove a whole class of mistakes.

## 04:20–05:12 | The file that breaks the rule

*Show a synthetic mount with `mountPath: /app/color` and `subPath: color`. Hold the answer for three seconds. Run `python -B runbook.py C`.*

Your turn. Same store, same ConfigMap. A developer says the app reads a file. Here’s the line that matters. The file is mounted using subPath. Does page one still apply?

This time our keyword search still likes page one. The second method sends us to page three. A ConfigMap file mounted using subPath won’t receive those source updates in place.

See why “it’s a file” wasn’t enough? If you only know the path shown in an error message, you may still need the mount definition. The useful follow-up question is how the file got there.

## 05:12–06:13 | Answer half a question

*Show a directory mount with no subPath. Change the file to coral on a paper prop and leave the app tile blue. Put up the two questions below, then run `python -B runbook.py A` and `python -B runbook.py D`.*

Let’s try a harder one. This is a regular directory mount. The file already says coral, but the application read it only at startup. Which page helps us explain why the application still says blue? And can we promise the user a change within thirty seconds?

Think about those separately.

For the first question, page one fits. The projected file changed. We need to check what makes this application read it again.

Now look at the timing question. The word “eventually” is doing a lot of work. Our manual gives no fixed deadline. Python returns a hold. Here’s how I’d explain that to the user. I can show you why the file and the screen disagree. I can’t give you a countdown from this evidence.

## 06:13–07:11 | Keep score honestly

*Run `python -B runbook.py E` then `python -B runbook.py all`. Show the actual result table and let the audience read it. Open `expected.json` separately.*

Case E is the ticket I’d expect to get in real life. The app has an old value. Nobody has told us how it consumes the setting. We should ask.

Here’s the answer key for the five examples. I chose the expected page or a hold before comparing the methods. The retrieval functions don’t read those answers.

The keyword method matches one case. The second matches all five. Look carefully at what five means. Three requests get the right page. Two get the right decision to hold. If a team said it answered five questions successfully, I’d ask to see that split.

These examples deliberately expose an ambiguity. We haven’t measured how well a real AI model performs on new tickets.

## 07:11–08:09 | Break the better version

*Open the test named `test_wrong_tags_are_a_known_limit`. Run `python -B -m unittest -v test_runbook`. Point out the last assertion of that test and the unchanged files.*

We got five out of five. Here’s a cheap way to break it.

In a temporary copy of the manual, swap the labels for environment variables and full volumes. Keep every sentence untouched. The page number still exists. The quote is still genuine. The wrong page gets through again.

Why does this test say OK? Because it proves we reproduced that failure. It checks that our tool can still be fooled by bad labels. I’d want a runbook owner to review the mapping and someone else to write new cases.

If you put a text generator after this, test its output too. Selecting a good page and writing a faithful explanation are two separate things you can get wrong.

## 08:09–08:45 | The handoff

*Keep the closing question visible before any end-screen link. Use a verified public destination only.*

The next time an assistant cites a page, try asking which condition on that page applies to your workload. For this store, “env” was worth more than seven matching words.

Here’s one for your own team. What single field in your runbook would stop a correct quote from leading someone astray? Share a made-up example so nobody has to post a real incident.

For a closer look at how Pods consume configuration, I’ve paired this lab with the Kubernetes Field Notes episode on stale settings.

*Omit the final link sentence if the companion lesson is not public or its link has not been verified. Recalculate viewer-facing chapter marks from the finished edit.*
