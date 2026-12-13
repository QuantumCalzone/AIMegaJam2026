# Switching branches under the open editor: restart it, don't reload Blueprints

After a build on `task/<ID>` in the main folder, `git switch dev` puts the old assets on disk while the editor still holds the new ones. In T135, `EditorLoadingAndSavingUtils.reload_packages` on five Blueprints that call each other's new functions (`WBP_Title` calling `BPC_Stagehand.TimerMode`) crashed the editor: the old title failed to compile against the half-reloaded component. Close the editor (save your own assets first) and start it again instead; the files on disk are right. Reloading one package that nothing else depends on is fine.

- Delete if: `reload_packages` survives a set of Blueprints that reference each other.
- Last confirmed useful: 2026-12-13
