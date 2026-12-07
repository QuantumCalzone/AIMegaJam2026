# A material recompile through Unreal MCP leaves the material unsaved

`MaterialTools.recompile` marks the material as changed in the editor, even when nothing was edited. A checker that recompiles to test a material leaves it unsaved, and Unreal MCP has no tool to reload or discard it. A later "save all" (`save_assets` with an empty list) would then rewrite files that belong to no task. A checker tests a material another way: read its compile errors from the editor log, or cook it in a dry run. A builder saves only its own assets by path, never all. Restarting the editor clears the mark. This happened in T119's check, for the three glow prop materials.

- Delete if: Unreal MCP gets a tool that reloads a package, or recompile stops marking the material.
- Last confirmed useful: 2026-12-07
