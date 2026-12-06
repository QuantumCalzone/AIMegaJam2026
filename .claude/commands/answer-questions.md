---
description: Go through the open questions one at a time, and unblock the tasks.
---
# Answer questions

This shows each open question from `waiting-on-you.md`, one at a time, with the recommended answer and the reason. The answer goes into the task, the question is removed, and the task can run again.

1. Run `git pull` on `main`. Read `waiting-on-you.md`. If it has no question, say so and stop.
2. Take the oldest question. Show the title of the task, the question, the recommended answer and the reason, in plain English. Wait for the answer. "Yes" or "ok" means the recommended answer.
3. If the user wants to skip the question, leave it and take the next one.
4. Write the answer in the task file under "Answers from the user": one line with the question in short and the answer. If the answer changes the goal or the "Done when" lines, change them too. The rules are in step 6 of `.claude/commands/add-task.md`.
5. Remove the question from `waiting-on-you.md`. If the task has no other open question, set its status to `todo` in the index, and set "Checks failed so far" to 0 in the task file.
6. Commit with the message `answer <ID>`, and push. Take the next question.
7. Report: name the tasks that can run again.
