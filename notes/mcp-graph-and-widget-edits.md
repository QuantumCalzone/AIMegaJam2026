# Changing graphs and widgets through Unreal MCP

Before a build writes Blueprint graphs or changes a widget's tree through Unreal MCP. These cost T133 time.

- `Tools/dslpp.py` expands nothing unless the file starts with a line `;;; GRAPH <name>`: add it to a copy of the `Graphs/` source, expand, and send the result to `write_graph_dsl`.
- `write_graph_dsl` on an `EventGraph` keeps the event chains that the code doesn't name, so send only the chain you change.
- `read_graph_dsl` can label a call with another class that has a function of the same name (`Class|FunctionalTest|SetResult` for `WBP_Stage.SetResult`). The node is right. Check with a compile and a `NHOS:` line, not with the read-back.
- Never print `ObjectTools.list_properties` of a widget: it is about 30 KB. The names are camelCase (`text`, `autoWrapText`, `visibility`, `font`; a slot's `padding`). `get_properties` and `set_properties` take them.
- A new widget: `UMGToolSet.AddWidget`, then `ToggleWidgetAsVariable`, then compile, and only then write a graph that names it (`Variables|WBP_Stage|Get<Name>`).
- Compiling a Blueprint that the level uses (`BP_Robot`) marks `L_Stage` unsaved, with no change in it. Save your own assets by path, never all.
- A value set on a Blueprint's component (`<BP>_C:<Name>_GEN_VARIABLE`) did not reach the robots placed in the level. Set it in BeginPlay.

- Delete if: Unreal MCP's graph and widget tools change, or `Graphs/README.md` says all of this.
- Last confirmed useful: 2026-12-10
