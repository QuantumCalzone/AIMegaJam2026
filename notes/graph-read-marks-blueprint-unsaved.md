# Reading a graph can mark the Blueprint unsaved

In T134's check, `BlueprintTools.read_graph_dsl` on `BP_Show.ComputePrompt`, a read, marked `BP_Show` unsaved. The editor then autosaved a copy to `Saved/Autosaves/` and compiled it in memory before the next PIE start, so later tests no longer ran on the saved assets. A checker changes no files, so after any graph read it looks at `AssetTools.is_dirty`, and where that is true it reloads the package from disk with editor Python, `unreal.EditorLoadingAndSavingUtils.reload_packages([unreal.find_package("/Game/NHOS/Core/BP_Show")])`. Never save it. A "Restore Packages" dialog at the next editor start comes from that autosave: skip it. To see which pins hold a text without reading the DSL, `find_nodes` and `get_node_infos` list each pin's value.

- Delete if: `read_graph_dsl` no longer marks a Blueprint unsaved.
- Last confirmed useful: 2026-12-10
