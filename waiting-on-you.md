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

### T123: May I install the newest UE 5.9 Preview and emsdk on this PC for the web spike?
- Recommended answer: yes, both on drive E: (UE 5.9 Preview beside 5.8.4 in `E:/Epic Games/UE_5.9`, emsdk at the version Epic names), and the throwaway project copy on E: too.
- Why: neither is installed, and the spike can't start without them. Estimated sizes: UE 5.9 Preview about 40 to 60 GB on disk (the Epic launcher shows the exact size before it starts), emsdk about 1.5 GB. E: has 297 GB free; C: has only 25 GB.
- Other choices: wait and skip T123 for now (T124 to T128 stay waiting); or install with fewer engine options (no debug symbols, Windows and web only) to save space.
- Asked: 2026-12-14 by CyberPower-GXi
