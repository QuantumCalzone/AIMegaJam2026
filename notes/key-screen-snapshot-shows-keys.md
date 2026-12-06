# The key screen shows saved API keys to a Slate snapshot

A `SlateInspectorToolset.Snapshot` of the game's key screen (title > Use my own API keys) prints the keys saved in `Local/llm_key.json` in clear text, so they land in the tool result and the chat. Rule 12 forbids that. When a check must open that screen, take no snapshot of it: find the Back button's ref with a snapshot of the title first if you can, or take a screenshot and never save or show it. This happened once in T118's check; the user was told.

- Delete if: the key screen masks its saved keys.
- Last confirmed useful: 2026-12-06
