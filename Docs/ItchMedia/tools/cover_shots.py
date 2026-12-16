"""Editor Python: stages and renders T113's cover candidates in a running PIE world. Saves no asset.

Each candidate is one entry in cover_shots.json next to this file (A, B, C from 2026-12-14; D, E, F from
2026-12-15, after cover_brief.md). Run it in the editor's console box
(Cmd) while PIE runs in this checkout's editor on the title screen, where the cast stands without scene costumes,
or let cover_render.py do it through Unreal MCP:

    py "<repo>/Docs/ItchMedia/tools/cover_shots.py" <candidate> [preview|full]
    py "<repo>/Docs/ItchMedia/tools/cover_shots.py" release

"preview" renders 1260 x 1000, to judge the framing fast; "full" (the default) renders 2520 x 2000, itch.io's
1.26 : 1 shape. The PNG goes to Saved/ItchMedia/cover/<candidate>_<mode>.png, with a .json beside it that records
what was staged. "release" puts back the camera, the lights and the faces and unpauses the game.

Everything happens at run time in the PIE world, with the game's own actors. Editor Python can't spawn an actor in
a PIE world, so nothing is spawned:
  1. Finds the five BP_Robot actors by PersonaId: human, visionary (OpenAI), worrier (Anthropic),
     overclocker (SpaceXAI), copycat (Meta). The seats change at each PIE start; the ids don't.
  2. Sets each face with the robot's own Emote(id) and, for "lit" robots, turns on the robot's own speaking
     spotlight with SetLit(true) (a spot straight down from 4.3 m). It waits for the faces to ease in, then
     pauses the game, so faces and gestures hold.
  3. While paused, moves each robot (location and yaw), as the show's own MoveTo would.
  4. Re-aims robots' speaking spotlights where "spots" says (the only extra lights: each robot carries one),
     shows a backdrop with BP_Backdrop.ShowBackdrop, and scales ("dim") or colors ("tint") the theater's lights.
  5. Moves the house camera (StageCamera) to the shot, sets its field of view from the focal length and a 36 mm
     sensor, locks its aspect to the render's, and turns on depth of field in its post-process settings
     (f-stop, focus distance, sensor width). The player controller ticks in full while paused, or the paused
     world keeps the old view. Then HighResShot renders the view, without the game's UI.

Watch for the PNG, or read Saved/ItchMedia/cover/cover_shots.log. The steps run on Slate post-tick callbacks,
so the console box returns at once.

cover_shots.json, per candidate (cm and degrees in the level's frame: the house is at -x, the backdrop at +x,
+y is the house's right; marks Center (-30, 0), Front (-190, 0), Back (220, 0); footlights at x -240):
  robots:   persona id -> {"loc": [x, y], "emote": id, "yaw": degrees | "camera" | persona id,
            "mix": 0..1 (with a persona id: part way from facing the camera to facing it), "yaw_add": degrees}
  lit:      persona ids whose own speaking spot goes on (SetLit)
  spots:    [{"from": persona id, "loc": [x, y, z], "look": [x, y, z], "intensity": cd, "color": [r, g, b],
            "inner": deg, "outer": deg, "radius": cm}]  that robot's spot, re-aimed (intensity 0 darkens a "lit"
            robot's spot and keeps only its brighter LED eyes)
  dim:      {"<light label in L_Stage>": factor}   tint: {"<light label>": [r, g, b]}
  backdrop: an id for ShowBackdrop ("" shows the plain dark flat)
  camera:   {"loc": [x, y, z], "look": [x, y, z] | persona id (with look_z), "focal": mm, "fstop": f,
            "focus": cm | persona id (with focus_z), "pp": {post-process field: value}}
cover_plan.py projects a candidate's robots to the frame, to place them before a render.
"""
import json
import math
import os
import sys
import time

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..")).replace("\\", "/")
OUT = ROOT + "/Saved/ItchMedia/cover"
PROVIDER = {"visionary": "OpenAI", "worrier": "Anthropic", "overclocker": "SpaceXAI", "copycat": "Meta", "human": "You"}
SPOT_REST = {"loc": unreal.Vector(0, 0, 430), "rot": unreal.Rotator(roll=0, pitch=-90, yaw=0), "intensity": 4000.0,
             "inner": 10.0, "outer": 20.0, "radius": 900.0}

CANDIDATES = {}


def _load_candidates():
    path = HERE + "/cover_shots.json"
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            CANDIDATES.update(json.load(f))


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def log(msg):
    os.makedirs(OUT, exist_ok=True)
    with open(OUT + "/cover_shots.log", "a", encoding="utf-8") as f:
        f.write("%s %s\n" % (time.strftime("%H:%M:%S"), msg))


def actors(w, cls_name):
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name() == cls_name]


def robots(w):
    return {str(a.get_editor_property("PersonaId")): a for a in actors(w, "BP_Robot_C")}


def level_lights(w):
    return {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Light)}


def house_camera(w):
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor):
        if a.get_actor_label() == "StageCamera":
            return a
    return unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor)[0]


def look_rot(frm, to):
    d = [to[i] - frm[i] for i in range(3)]
    yaw = math.degrees(math.atan2(d[1], d[0]))
    pitch = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)


def saved():
    if not hasattr(unreal, "_t113_cover"):
        unreal._t113_cover = {"camera": None, "dim": {}, "tint": {}, "spots": set(), "lit": set()}
    unreal._t113_cover.setdefault("tint", {})
    return unreal._t113_cover


def restore(w):
    """Puts back what the last candidate changed (camera, spots, lights, faces); leaves the game paused or not."""
    s = saved()
    cam = house_camera(w)
    cc = cam.get_editor_property("camera_component")
    if s["camera"]:
        loc, rot, fov, pp, ar, asp = s["camera"]
        cam.set_actor_location_and_rotation(loc, rot, False, True)
        cc.set_editor_property("field_of_view", fov)
        cc.set_editor_property("post_process_settings", pp)
        cc.set_editor_property("constrain_aspect_ratio", ar)
        cc.set_editor_property("aspect_ratio", asp)
        s["camera"] = None
    lights = level_lights(w)
    for label, i in s["dim"].items():
        if label in lights:
            lights[label].get_component_by_class(unreal.LightComponent).set_intensity(i)
    s["dim"] = {}
    for label, c in s["tint"].items():
        if label in lights:
            lights[label].get_component_by_class(unreal.LightComponent).set_light_color(c)
    s["tint"] = {}
    bots = robots(w)
    for pid in s["spots"]:
        if pid in bots:
            sp = bots[pid].get_component_by_class(unreal.SpotLightComponent)
            sp.set_editor_property("relative_location", SPOT_REST["loc"])
            sp.set_editor_property("relative_rotation", SPOT_REST["rot"])
            sp.set_intensity(SPOT_REST["intensity"])
            sp.set_inner_cone_angle(SPOT_REST["inner"])
            sp.set_outer_cone_angle(SPOT_REST["outer"])
            sp.set_attenuation_radius(SPOT_REST["radius"])
            sp.set_light_color(unreal.LinearColor(1, 1, 1, 1))
            sp.set_visibility(False)
    s["spots"] = set()
    for pid in s["lit"]:
        if pid in bots:
            bots[pid].call_method("SetLit", (False,))
    s["lit"] = set()


def release(w):
    restore(w)
    for b in robots(w).values():
        b.call_method("EmoteStop")
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    pc.set_editor_property("should_perform_full_tick_when_paused", False)
    unreal.GameplayStatics.set_game_paused(w, False)
    log("released")


def main(argv):
    _load_candidates()
    w = world()
    if w is None:
        raise RuntimeError("no PIE world: start PIE first")
    name = argv[0] if argv else "A"
    if name == "release":
        release(w)
        return
    mode = argv[1] if len(argv) > 1 else "full"
    cfg = CANDIDATES[name]
    size = (2520, 2000) if mode == "full" else (1260, 1000)
    if mode == "full" and "size" in cfg:
        size = tuple(cfg["size"])
    os.makedirs(OUT, exist_ok=True)
    png = "%s/%s_%s.png" % (OUT, name, mode)
    if os.path.exists(png):
        os.remove(png)
    st = {"wake": 0.0}

    def script():
        unreal.GameplayStatics.set_game_paused(w, False)
        restore(w)
        s = saved()
        bots = robots(w)
        missing = [p for p in cfg["robots"] if p not in bots]
        if missing:
            log("%s: missing robots %s (found %s)" % (name, missing, list(bots)))
            return
        if "backdrop" in cfg:
            for bd in actors(w, "BP_Backdrop_C"):
                bd.call_method("ShowBackdrop", (cfg["backdrop"],))
        # 1. Faces, gestures and the speaking spots, through the robots' own functions.
        for pid in cfg["robots"]:
            bots[pid].call_method("EmoteStop")
        yield 0.2
        for pid, r in cfg["robots"].items():
            if r.get("emote"):
                bots[pid].call_method("Emote", (r["emote"],))
        for pid in cfg.get("lit", []):
            bots[pid].call_method("SetLit", (True,))
            s["lit"].add(pid)
        yield float(cfg.get("ease", 0.8))
        unreal.GameplayStatics.set_game_paused(w, True)
        yield 0.1
        # 2. Places and yaws, while paused.
        locs = {}
        for pid, r in cfg["robots"].items():
            b = bots[pid]
            l = b.get_actor_location()
            if "loc" in r:
                l = unreal.Vector(float(r["loc"][0]), float(r["loc"][1]), l.z)
                b.set_actor_location(l, False, True)
            locs[pid] = l
        cam_xy = cfg["camera"]["loc"]
        for pid, r in cfg["robots"].items():
            yaw = r.get("yaw")
            me = locs[pid]
            to_cam = math.degrees(math.atan2(cam_xy[1] - me.y, cam_xy[0] - me.x))
            if yaw == "camera":
                yaw = to_cam
            elif isinstance(yaw, str):
                t = locs[yaw]
                yaw = math.degrees(math.atan2(t.y - me.y, t.x - me.x))
                if "mix" in r:
                    # Part way from facing the camera to facing the target, so the face shows in three-quarters.
                    d = (yaw - to_cam + 180.0) % 360.0 - 180.0
                    yaw = to_cam + float(r["mix"]) * d
            if yaw is not None:
                yaw = float(yaw) + float(r.get("yaw_add", 0.0))
                bots[pid].set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), True)
        # 3. The theater's lights, scaled for this shot only.
        lights = level_lights(w)
        for label, k in cfg.get("dim", {}).items():
            if label not in lights:
                log("%s: no light %s" % (name, label))
                continue
            lc = lights[label].get_component_by_class(unreal.LightComponent)
            s["dim"].setdefault(label, lc.intensity)
            lc.set_intensity(s["dim"][label] * float(k))
        for label, rgb in cfg.get("tint", {}).items():
            if label not in lights:
                log("%s: no light %s" % (name, label))
                continue
            lc = lights[label].get_component_by_class(unreal.LightComponent)
            if label not in s["tint"]:
                c = lc.get_editor_property("light_color")
                s["tint"][label] = unreal.LinearColor(c.r / 255.0, c.g / 255.0, c.b / 255.0, 1.0)
            lc.set_light_color(unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
        # 4. Spare speaking spots, re-aimed.
        for L in cfg.get("spots", []):
            sp = bots[L["from"]].get_component_by_class(unreal.SpotLightComponent)
            s["spots"].add(L["from"])
            loc = unreal.Vector(*[float(v) for v in L["loc"]])
            sp.set_world_location_and_rotation(loc, look_rot(L["loc"], L["look"]), False, True)
            sp.set_intensity(float(L.get("intensity", 2000)))
            sp.set_inner_cone_angle(float(L.get("inner", 10)))
            sp.set_outer_cone_angle(float(L.get("outer", 20)))
            sp.set_attenuation_radius(float(L.get("radius", 1500)))
            c = L.get("color", [1, 1, 1])
            sp.set_light_color(unreal.LinearColor(c[0], c[1], c[2], 1.0))
            sp.set_visibility(True)
        # 5. The camera, with real depth of field.
        C = cfg["camera"]
        cam = house_camera(w)
        cc = cam.get_editor_property("camera_component")
        if s["camera"] is None:
            s["camera"] = (cam.get_actor_location(), cam.get_actor_rotation(), cc.get_editor_property("field_of_view"),
                           cc.get_editor_property("post_process_settings"), cc.get_editor_property("constrain_aspect_ratio"),
                           cc.get_editor_property("aspect_ratio"))
        look = C["look"]
        if isinstance(look, str):
            l = locs[look]
            look = [l.x, l.y, float(C.get("look_z", 120))]
        cam.set_actor_location_and_rotation(unreal.Vector(*[float(v) for v in C["loc"]]), look_rot(C["loc"], look), False, True)
        sensor = float(C.get("sensor", 36.0))
        focal = float(C.get("focal", 35.0))
        cc.set_editor_property("field_of_view", math.degrees(2 * math.atan(sensor / (2 * focal))))
        # The render's own shape, so the field of view is the lens's across the whole width (unconstrained, the
        # engine kept the PIE window's 16:9 height and the 1.26 : 1 shot came out about 0.7 times as wide).
        cc.set_editor_property("aspect_ratio", size[0] / size[1])
        cc.set_editor_property("constrain_aspect_ratio", True)
        focus = C.get("focus", 400)
        if isinstance(focus, str):
            l = locs[focus]
            fz = float(C.get("focus_z", 130))
            focus = math.sqrt((l.x - C["loc"][0]) ** 2 + (l.y - C["loc"][1]) ** 2 + (fz - C["loc"][2]) ** 2)
        pp = cc.get_editor_property("post_process_settings")
        for k, v in (("depth_of_field_fstop", float(C.get("fstop", 2.8))), ("depth_of_field_min_fstop", 0.7),
                     ("depth_of_field_focal_distance", float(focus)), ("depth_of_field_sensor_width", sensor)):
            pp.set_editor_property("override_" + k, True)
            pp.set_editor_property(k, v)
        for k, v in C.get("pp", {}).items():
            pp.set_editor_property("override_" + k, True)
            pp.set_editor_property(k, v)
        cc.set_editor_property("post_process_settings", pp)
        cc.set_editor_property("post_process_blend_weight", 1.0)
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        # While the game is paused the world updates no camera, unless the player controller ticks in full.
        pc.set_editor_property("should_perform_full_tick_when_paused", True)
        pc.set_view_target_with_blend(cam, 0.0)
        for cmd in ["DisableAllScreenMessages"] + cfg.get("cvars", []):
            unreal.SystemLibrary.execute_console_command(w, cmd)
        # Let Lumen, the shadows and the temporal filters settle on the new view.
        yield float(cfg.get("settle", 3.0))
        unreal.SystemLibrary.execute_console_command(w, "HighResShot %dx%d filename=%s" % (size[0], size[1], png))
        t0 = time.time()
        while not (os.path.exists(png) and os.path.getsize(png) > 0 and time.time() - os.path.getmtime(png) > 0.5):
            if time.time() - t0 > 90:
                log("%s: no file after 90 s" % name)
                return
            yield 0.1
        rec = {"candidate": name, "mode": mode, "size": size, "config": cfg, "focus_cm": focus,
               "robots": {PROVIDER.get(p, p): [round(locs[p].x), round(locs[p].y)] for p in locs}}
        with open(png[:-4] + ".json", "w", encoding="utf-8") as f:
            json.dump(rec, f, indent=1)
        log("%s: wrote %s" % (name, png))

    co = script()

    def tick(dt):
        if time.time() < st["wake"]:
            return
        try:
            st["wake"] = time.time() + float(next(co) or 0.0)
        except StopIteration:
            unreal.unregister_slate_post_tick_callback(st["h"])
        except Exception as e:
            log("%s: error %s: %s" % (name, type(e).__name__, e))
            unreal.unregister_slate_post_tick_callback(st["h"])

    st["h"] = unreal.register_slate_post_tick_callback(tick)


main(sys.argv[1:])
