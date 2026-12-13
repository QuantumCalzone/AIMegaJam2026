# Waiting on you

These are the questions that agents need you to answer before a blocked task can go on. Each one has a recommended answer and a short reason. Run `/answer-questions` to go through them one at a time.

Layout of a question:

```
### <ID>: the question in one sentence
- Recommended answer: what the agent would choose.
- Why: one line.
- Asked: <date> by <agent name>
```

## Questions

### T135: Which text sizes should the title offer?
- Recommended answer: 100%, 115% and 125%.
- Why: 125% fits every screen I tried at 1280 × 720; at 150% the title is cut off and a robot stands behind the role card, which needs a new layout (its own task).
- Asked: 2026-12-13 by CyberPower-GXi

### T135: How much time should Extra time give?
- Recommended answer: twice the time. A scene turn gets 60 s (now 30), a last word and a reaction get 30 s (now 15).
- Why: 60 s is the figure from the accessibility pass, and one rule for all three timers is easy to explain on the title.
- Asked: 2026-12-13 by CyberPower-GXi

### T135: May I add the two options to the design docs?
- Recommended answer: yes. `TurnInput.md` says after each timer that Extra time doubles it; `ArtInspiration.md` gets one line on the Text size and Extra time options in "Tonight's show".
- Why: the docs then match the game. The exact words are under "Findings" in `Docs/tasks/T135.md` on the branch `task/T135`.
- Asked: 2026-12-13 by CyberPower-GXi
