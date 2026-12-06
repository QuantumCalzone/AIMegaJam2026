---
description: Delete the notes that no longer apply, and list the notes that nobody confirmed for 30 days.
---
# Clean up notes

This keeps the shared notes few and true. It deletes each note whose "Delete if" condition is met. It lists the notes that nobody confirmed as useful in the last 30 days, so that you can decide about them.

1. Run `git pull` on `main`. Read `notes/index.md` and every note. This is the only command that reads them all.
2. Check the "Delete if" condition of each note against the project as it is now. If the condition is met, delete the note and its index line. If you are not sure, keep the note.
3. If two notes cover the same subject, merge them into one.
4. Commit with the message `clean notes`, and push.
5. Report: name each deleted note with its reason. List each note whose "Last confirmed useful" date is more than 30 days old, with that date. Do not delete those.
6. Ask the user which of the listed notes to delete. Delete those, commit, and push.
