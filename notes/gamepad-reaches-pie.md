# A gamepad in use reaches the test game

In T134's second check the person was playing another game with a gamepad, and Unreal took that gamepad's input in the background. In PIE it pressed the title's buttons: Use my own API keys, Save and Play, Test keys and the tips toggle. The game then wrote an empty `Local/llm_key.json` (the real file was moved aside for a capture) and `Local/progress.json`. A stray press on a focused Play button would start a show on our keys, which costs money. Before a PIE session that sits on the title, set `"health_test"` in `Local/switches.json` so that Play is greyed out (`Docs/switches.example.json`), or set `Slate.RequireFocusForGamepadInput 1` for the session and put it back to 0. Start a game window with `-NoGamepad`. After the session, look at `Local/` for files the game wrote.

- Delete if: the game ignores gamepads, or a check never leaves the title open.
- Last confirmed useful: 2026-12-10
