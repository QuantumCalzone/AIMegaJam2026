# No Humans On Set: brief

Status: approved

No Humans On Set is a social-deduction game of about 15 minutes, first made for the 2026 Epic AI MegaJam. You are the only human in the cast of an all-AI improv show, and you win by fooling the AIs. It is for players who want to find out if they can pass as a machine.

## Why it exists

The fantasy: you are the only human in an all-AI cast, and you win by fooling them. The peak: an actor is cut, the reveal says "AI", and you watch the machines realize that they voted out one of their own. The design is in [Docs/GameDesign.md](Docs/GameDesign.md).

## Who it is for

One player at a desktop computer, who found the game on itch.io and is curious how today's AIs talk and reason. They play a whole show in one sitting, with no account and no API key of their own.

## Platforms

Windows first, and macOS. A web build is planned. It starts with a spike on the Unreal Engine 5.9 Preview.

## What it does

- A show runs in rounds: Scene Prep, the Scene, Free Talk and the Cut, until two actors remain or the last scene ends.
- Four AI actors play with you, each on its own provider: OpenAI, Anthropic, SpaceXAI and Meta.
- The scenes are seven film parodies, each with its roles, costumes, props and backdrop.
- On your turn, you click to build an action and type a short line, against a timer.
- There are three ways to play: Test for Free, Play on our relay, and Play with your own API keys.
- A stagehand explains each rule once, on your first show.
- The game sends anonymous play stats to our relay.

## Out of scope

- An Android release (your verdict on 2026-11-20).
- C++ code. The project is Blueprint-only.
- The names and the looks of real people.
- Not planned yet: a fifth persona, more scene cards and notes, a click on the stage to fill the action's target, and number keys to pick an action.

## First version

The first version is done. It was the jam build: one full show against the AI cast, which you can win or lose. The first release went to itch.io on 2026-11-20.

## Built with

Project type: Unreal

- Unreal Engine 5.8.4, Blueprint-only: nobody needs a compiler to change the game.
- Unreal MCP: agents change Blueprints and levels through the running editor.
- JSON data files for prompts and settings: they show their changes in git, and change without a new build.
- A relay on Cloudflare Workers: it holds our provider keys, so players need none.
- Python tools for checks, builds and stats, and butler for uploads to itch.io.
- Git LFS for the binary assets.
