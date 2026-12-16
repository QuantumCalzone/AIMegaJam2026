# Uploading to the itch.io page and YouTube through Claude in Chrome

On 2026-12-16 an agent put T113's cover, five screenshots and trailer on the itch.io page through my person's own Chrome, after they said so in chat. The trailer is on YouTube, unlisted, at https://youtu.be/MHp_OGF3haM (channel signed in to that Chrome), and that link is in the page's "Gameplay video" field; the field held https://youtu.be/__89E75RDJI before. `Docs/ItchPage.md`'s Gameplay video row still shows a blank for the link: fill it in the next task that touches that file.

- The app's built-in browser is not signed in to itch.io and gets a bot check there. Use Claude in Chrome, and only after my person says so. Ask them for the YouTube visibility; never pick it.
- The page is project 5384864 (`no-humans-on-set`). Leave the build files and the project "No Humans On Set (Jam Submission)" alone.
- itch.io makes its file input only when its button is pressed, which opens a file dialog an agent cannot see. Replace `HTMLInputElement.prototype.click` for file inputs with a function that puts the input on the page, press the button, give the input its file with the browser's file upload, then put `click` back. Add screenshots one per button press, so the order holds.
- The file upload takes 10 MB a call. For a bigger file (the 32 MB trailer): split it into parts, upload each part to a file input you add to the page, join them in the page with `new File(parts, name)`, check the SHA-256 against the file on disk, and set it on YouTube Studio's `input[name=Filedata]` with a `DataTransfer`.

- Delete if: the page's media is uploaded by a script, or `Docs/ItchPage.md` holds all of this.
- Last confirmed useful: 2026-12-16
