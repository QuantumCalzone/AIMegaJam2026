# Changing graphs and widgets through Unreal MCP

Before a build writes Blueprint graphs or changes a widget's tree through Unreal MCP. These cost T133 time.

- `Tools/dslpp.py` expands nothing unless the file starts with a line `;;; GRAPH <name>`: add it to a copy of the `Graphs/` source, expand, and send the result to `write_graph_dsl`.
- `write_graph_dsl` on an `EventGraph` keeps the event chains that the code doesn't name, so send only the chain you change.
- `read_graph_dsl` can label a call with another class that has a function of the same name (`Class|FunctionalTest|SetResult` for `WBP_Stage.SetResult`). The node is right. Check with a compile and a `NHOS:` line, not with the read-back.
- Never print `ObjectTools.list_properties` of a widget: it is about 30 KB. The names are camelCase (`text`, `autoWrapText`, `visibility`, `font`; a slot's `padding`). `get_properties` and `set_properties` take them.
- A new widget: `UMGToolSet.AddWidget`, then `ToggleWidgetAsVariable`, then compile, and only then write a graph that names it (`Variables|WBP_Stage|Get<Name>`).
- Compiling a Blueprint that the level uses (`BP_Robot`) marks `L_Stage` unsaved, with no change in it. Save your own assets by path, never all.
- A value set on a Blueprint's component (`<BP>_C:<Name>_GEN_VARIABLE`) did not reach the robots placed in the level. Set it in BeginPlay.
- Give a new function its output (`add_function_param`, `input_param` false) before `write_graph_dsl`: with no output yet, `(return x)` is dropped without a word (T134).
- `retarget_node_class` refuses a call to the Blueprint's own function. To move such calls to a function library: `create_node` the new call, connect its pins like the old node's, delete the old node. `find_nodes` wants the title without spaces ("ShowRing") (T134).
- Long code needn't go through the chat: expand it to a `.txt` under `Saved/`, and let an `execute_tool_script` read it with `AssetTools.read_file` and pass it to `write_graph_dsl` (T134).
- `set_pin_value` does not mark the Blueprint unsaved, so `save_assets` answers true and writes nothing. After a save, look at the file's time. To save anyway, run editor Python: `unreal.EditorAssetLibrary.save_asset("/Game/...", only_if_is_dirty=False)` (T134).

- Delete if: Unreal MCP's graph and widget tools change, or `Graphs/README.md` says all of this.
- Last confirmed useful: 2026-12-10
