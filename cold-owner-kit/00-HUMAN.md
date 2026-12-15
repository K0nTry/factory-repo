# Wake-up test kit — your part (no tech skills needed)

You are testing one thing: **when your AI assistant finishes, stalls, spends a lot, or gets blocked — do you find out within the promised time?**

## What you do (3 things)

1. **Keep this computer on and plugged in for about 2 hours.** Do not let it sleep. Keep the chat window where your Muse runs visible (or nearby).
2. Open your Muse (the AI assistant in T3 Code) and **paste the text from `01-MUSE.md`** exactly as it is. Your setup code is the letter Kostas gave you: **A** or **B**. Type it where the instructions ask.
3. When the assistant asks you a question during the test, **answer it** (any colour). When it asks "did you see my message just now?", answer honestly yes/no. At the end, **send Kostas only the one CSV file** the assistant made. Nothing else.

## Privacy

- Your CSV contains only times and yes/no answers. **No names, no emails, no file paths from your computer.**
- The test uses throwaway temp files only, in a folder named `wakeup-test` inside your system's temp folder. The assistant deletes that folder when done.
- Your real projects are never touched. If anything looks wrong, use the stop rule below.

## Stop rules (either you or the assistant may stop)

- Stop immediately if the assistant tries to change anything outside the `wakeup-test` temp folder.
- Stop if the computer is about to sleep or you must use it — tell the assistant "stop the test", it writes down what it has, and you send that partial CSV. A partial CSV is honest data, not a failure of yours.
- If you are unsure about any step, stop and ask Kostas. Guessing ruins the measurement.

## What "good" looks like

The assistant runs 20 short fake tasks (about 30–90 minutes total). You just watch for its messages: finish notices within **90 seconds**, stall warnings within **20 minutes**. That's the whole test.
