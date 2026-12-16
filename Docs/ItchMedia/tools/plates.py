"""Editor Python: renders T113's no-UI stage plates frame by frame at a fixed 60 fps in a running PIE world. Saves no asset.

    py "<repo>/Docs/ItchMedia/tools/plates.py" <plate> [<plate> ...]     render each plate in plates.json, in turn
    py "<repo>/Docs/ItchMedia/tools/plates.py" preview <plate> ...          only the first, middle and last frame, to
                                                                              Saved/ItchMedia/plates/preview/
    py "<repo>/Docs/ItchMedia/tools/plates.py" stop                         stop and put everything back
    then:  python Docs/ItchMedia/tools/plates_encode.py <plate> ...          PNG frames -> Saved/ItchMedia/plates/<plate>.mp4

Why frame by frame: on 2026-12-15 the PC sat on its lock screen, where Windows composes no window, so a real-time
window capture (record.py) got nothing; the engine's own HighResShot still renders. Stepping also makes every move
perfectly smooth: the engine runs with a fixed time step (UEngine.bUseFixedFrameRate, 60, set at run time and put
back after), and for each frame this script lets the world run exactly one tick (1/60 s of game time: faces ease,
gestures and idle bobs play), pauses it, sets the camera, the robots' yaws and the lights for that frame's time,
lets the paused view settle for a few frames (Lumen and the temporal AA converge on the still state), and takes a
HighResShot (no UI: the game's widgets and the speech bubbles are not in it). About 1 s a frame at 1920 x 1080.
Frames go to Saved/ItchMedia/plates/<plate>/f_00000.png ..., a log to Saved/ItchMedia/plates/plates.log.

plates.json beside this file holds the plates. Each one:
    "base":     a candidate in cover_shots.json to start from (robots, lit, spots, dim, tint, backdrop, camera);
                every other key here replaces that key of the base
    "robots":   persona id -> {"loc": [x, y], "emote": id, "yaw": as cover_shots.py, "mix", "yaw_add",
                "yaw_keys": [[t, yaw spec, mix], ...] (eased between keys), "emote_at": [[t, id], ...]}
    "seconds", "fps" (60), "warmup" (s of stepped ticks before frame 0, so faces have eased in; 2.8 or more when any
                robot is "lit": SetLit(true) also makes it talk for 2.6 s, mouth flapping and body bouncing), "settle" (paused
                frames before each shot, default 3)
    "camera_keys": [{"t": s, "loc", "look", "look_z", "focal", "fstop", "focus", "focus_z"}, ...], eased by "ease"
                ("inout", "in", "out", "linear"); or "camera" (one fixed camera, as in cover_shots.json); "house"
                in loc/look means the game's own StageCamera position / aim
    "dim_keys": [[t, {light label: factor}], ...] light intensity factors over time (eased), on top of "dim"
    "keep_pp":  true: leave StageCamera's post-process as the game has it (f/2.8, exposure bias 5.1). The level's
                post-process is manual exposure with physical camera exposure, so a camera's f-stop changes the
                brightness too: change "fstop" and the exposure follows (2 x log2 of the ratio, in stops)
    "prop_path": {"prop": name, "from": [x,y,z], "to": [x,y,z], "height": cm, "t0": s, "t1": s, "spin": deg/s,
                "hold_from": robot id (prop sits there before t0), "rest": [x,y,z] (after t1)}
    Mind each emote's gesture (emotes.json): worried's "tremble" (11 Hz) and scared's "cower" (12 Hz) never stop, and
    with no motion blur they buzz in a close-up; angry's "shake" is a 1 s burst. Calling Emote every frame to freeze
    the waves broke the face (it never eased in), so the plates pick calmer emotes for the box in close shots.
    "size": [1920, 1080]
"""
import json
import math
import os
import sys
import time

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..")).replace("\\", "/")
OUT = ROOT + "/Saved/ItchMedia/plates"
def emote_holds():
    """Seconds after which each emote is called again to keep its face (emotes.json). A new call restarts the
    gesture's waves at phase 0, so for a gesture that waves for ever (secs 0) the call waits for a zero of its
    slowest wave: lean_in's 0.35 Hz yaw re-started mid-swing snapped the head 5 degrees in one frame."""
    try:
        with open(ROOT + "/Content/NHOS/Data/emotes.json", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return {}
    gest = data.get("gestures", {})
    out = {}
    for e in data["emotes"]:
        every = float(e.get("hold", 3)) - 0.15
        waves = [w for w in gest.get(e.get("gesture", ""), {}).get("waves", []) if float(w.get("secs", 0)) == 0]
        if waves:
            half = 0.5 / min(float(w["hz"]) for w in waves)
            every = max(half, math.floor(every / half) * half)
        out[e["id"]] = every
    return out


SPOT_REST = {"loc": unreal.Vector(0, 0, 430), "rot": unreal.Rotator(roll=0, pitch=-90, yaw=0), "intensity": 4000.0,
             "inner": 10.0, "outer": 20.0, "radius": 900.0}


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def log(msg):
    os.makedirs(OUT, exist_ok=True)
    with open(OUT + "/plates.log", "a", encoding="utf-8") as f:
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
    return unreal.Rotator(roll=0.0, pitch=math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))),
                          yaw=math.degrees(math.atan2(d[1], d[0])))


def ease(u, kind):
    u = max(0.0, min(1.0, u))
    if kind == "linear":
        return u
    if kind == "in":
        return u * u
    if kind == "out":
        return 1 - (1 - u) * (1 - u)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    if isinstance(a, (list, tuple)):
        return [lerp(x, y, u) for x, y in zip(a, b)]
    return a + (b - a) * u


def keyed(keys, t, kind="inout"):
    """keys: [[t, value], ...] sorted; value numbers or lists; eased between neighbours."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return lerp(v0, v1, ease((t - t0) / max(t1 - t0, 1e-6), kind))
    return keys[-1][1]


def state():
    if not hasattr(unreal, "_t113_plates"):
        unreal._t113_plates = {"camera": None, "dim": {}, "tint": {}, "spots": set(), "lit": set(), "props": {},
                               "robots": {}, "engine": None, "h": None}
    return unreal._t113_plates


def restore(w):
    s = state()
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
    for pid, (loc, rot) in s["robots"].items():
        if pid in bots:
            bots[pid].set_actor_location_and_rotation(loc, rot, False, True)
    s["robots"] = {}
    props = {str(p.get_editor_property("PropName")): p for p in actors(w, "BP_Prop_C")}
    for name, (loc, rot) in s["props"].items():
        if name in props:
            props[name].set_actor_location_and_rotation(loc, rot, False, True)
    s["props"] = {}
    for b in bots.values():
        b.call_method("EmoteStop")
    if s["engine"] is not None:
        eng = unreal.find_object(None, "/Engine/Transient.UnrealEdEngine_0")
        eng.set_editor_property("bUseFixedFrameRate", s["engine"][0])
        eng.set_editor_property("FixedFrameRate", s["engine"][1])
        s["engine"] = None
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    pc.set_editor_property("should_perform_full_tick_when_paused", False)
    unreal.GameplayStatics.set_game_paused(w, False)


def stop():
    s = state()
    if s.get("h") is not None:
        unreal.unregister_slate_post_tick_callback(s["h"])
        s["h"] = None
    w = world()
    if w is not None:
        restore(w)
    log("stopped, all put back")


def load_specs():
    with open(HERE + "/plates.json", encoding="utf-8") as f:
        plates = json.load(f)
    with open(HERE + "/cover_shots.json", encoding="utf-8") as f:
        cover = json.load(f)
    return plates, cover


def resolve(name, plates, cover):
    p = dict(plates[name])
    if "base" in p:
        cfg = json.loads(json.dumps(cover[p["base"]]))
        for k, v in p.items():
            if k == "robots" and "robots" in cfg:
                for pid, r in v.items():
                    cfg["robots"].setdefault(pid, {}).update(r)
            else:
                cfg[k] = v
        return cfg
    return p


def run(names, preview=False):
    stop_prev = state().get("h")
    if stop_prev is not None:
        unreal.unregister_slate_post_tick_callback(stop_prev)
        state()["h"] = None
    plates, cover = load_specs()
    w = world()
    if w is None:
        raise RuntimeError("no PIE world: start PIE first")
    st = {"wake_tick": 0, "tick": 0, "wake_t": 0.0}

    def ticks(n):
        return ("ticks", n)

    def stage_static(cfg, bots):
        s = state()
        restore(w)
        eng = unreal.find_object(None, "/Engine/Transient.UnrealEdEngine_0")
        s["engine"] = (eng.get_editor_property("bUseFixedFrameRate"), eng.get_editor_property("FixedFrameRate"))
        eng.set_editor_property("FixedFrameRate", float(cfg.get("fps", 60)))
        eng.set_editor_property("bUseFixedFrameRate", True)
        for pid, b in bots.items():
            s["robots"][pid] = (b.get_actor_location(), b.get_actor_rotation())
        for p in actors(w, "BP_Prop_C"):
            s["props"][str(p.get_editor_property("PropName"))] = (p.get_actor_location(), p.get_actor_rotation())
        if "backdrop" in cfg:
            for bd in actors(w, "BP_Backdrop_C"):
                bd.call_method("ShowBackdrop", (cfg["backdrop"],))
        for pid in cfg.get("robots", {}):
            bots[pid].call_method("EmoteStop")
        for pid in cfg.get("lit", []):
            bots[pid].call_method("SetLit", (True,))
            s["lit"].add(pid)
        lights = level_lights(w)
        for label, rgb in cfg.get("tint", {}).items():
            if label in lights:
                lc = lights[label].get_component_by_class(unreal.LightComponent)
                if label not in s["tint"]:
                    c = lc.get_editor_property("light_color")
                    s["tint"][label] = unreal.LinearColor(c.r / 255.0, c.g / 255.0, c.b / 255.0, 1.0)
                lc.set_light_color(unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
        for label in lights:
            lc = lights[label].get_component_by_class(unreal.LightComponent)
            s["dim"].setdefault(label, lc.intensity)
        for L in cfg.get("spots", []):
            sp = bots[L["from"]].get_component_by_class(unreal.SpotLightComponent)
            s["spots"].add(L["from"])
            sp.set_world_location_and_rotation(unreal.Vector(*[float(v) for v in L["loc"]]), look_rot(L["loc"], L["look"]), False, True)
            sp.set_intensity(float(L.get("intensity", 2000)))
            sp.set_inner_cone_angle(float(L.get("inner", 10)))
            sp.set_outer_cone_angle(float(L.get("outer", 20)))
            sp.set_attenuation_radius(float(L.get("radius", 1500)))
            c = L.get("color", [1, 1, 1])
            sp.set_light_color(unreal.LinearColor(c[0], c[1], c[2], 1.0))
            sp.set_visibility(float(L.get("intensity", 2000)) > 0)
        cam = house_camera(w)
        cc = cam.get_editor_property("camera_component")
        s["camera"] = (cam.get_actor_location(), cam.get_actor_rotation(), cc.get_editor_property("field_of_view"),
                       cc.get_editor_property("post_process_settings"), cc.get_editor_property("constrain_aspect_ratio"),
                       cc.get_editor_property("aspect_ratio"))
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        pc.set_editor_property("should_perform_full_tick_when_paused", True)
        pc.set_view_target_with_blend(cam, 0.0)
        unreal.SystemLibrary.execute_console_command(w, "DisableAllScreenMessages")

    def place_robots(cfg, bots, t, cam_xy):
        locs = {}
        for pid, b in bots.items():
            r = cfg.get("robots", {}).get(pid, {})
            l = b.get_actor_location()
            if "loc" in r:
                l = unreal.Vector(float(r["loc"][0]), float(r["loc"][1]), l.z)
                b.set_actor_location(l, False, True)
            locs[pid] = l

        def yaw_of(pid, spec, mix):
            me = locs[pid]
            to_cam = math.degrees(math.atan2(cam_xy[1] - me.y, cam_xy[0] - me.x))
            if spec == "camera":
                return to_cam
            if isinstance(spec, str):
                tg = locs[spec]
                y = math.degrees(math.atan2(tg.y - me.y, tg.x - me.x))
                if mix is not None:
                    d = (y - to_cam + 180.0) % 360.0 - 180.0
                    y = to_cam + float(mix) * d
                return y
            return float(spec)

        for pid, r in cfg.get("robots", {}).items():
            if "yaw_keys" in r:
                ks = [[k[0], yaw_of(pid, k[1], k[2] if len(k) > 2 else None)] for k in r["yaw_keys"]]
                # unwrap so the turn takes the short way
                for i in range(1, len(ks)):
                    ks[i][1] = ks[i - 1][1] + ((ks[i][1] - ks[i - 1][1] + 180.0) % 360.0 - 180.0)
                yaw = keyed(ks, t)
            elif r.get("yaw") is not None:
                yaw = yaw_of(pid, r["yaw"], r.get("mix"))
            else:
                continue
            yaw += float(r.get("yaw_add", 0.0))
            bots[pid].set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), True)
        return locs

    def camera_at(cfg, locs, t):
        keys = cfg.get("camera_keys") or [dict(cfg["camera"], t=0)]
        hc = state()["camera"]
        house_loc = [hc[0].x, hc[0].y, hc[0].z]
        f = hc[1].get_forward_vector()
        house_look = [house_loc[0] + f.x * 1000, house_loc[1] + f.y * 1000, house_loc[2] + f.z * 1000]

        def pt(v, z_key, k):
            if v == "house_loc":
                return house_loc
            if v == "house_look":
                return house_look
            if isinstance(v, str):
                l = locs[v]
                return [l.x, l.y, float(k.get(z_key, 120))]
            return [float(x) for x in v]

        def solve(k):
            loc = pt(k["loc"], None, k)
            look = pt(k["look"], "look_z", k)
            focus = k.get("focus", 400)
            if isinstance(focus, str):
                l = locs[focus]
                fz = float(k.get("focus_z", 130))
                focus = math.sqrt((l.x - loc[0]) ** 2 + (l.y - loc[1]) ** 2 + (fz - loc[2]) ** 2)
            return {"loc": loc, "look": look, "focal": float(k.get("focal", 35)), "fstop": float(k.get("fstop", 2.8)),
                    "focus": float(focus), "fov": k.get("fov")}

        solved = [(float(k.get("t", 0)), solve(k)) for k in keys]
        kind = cfg.get("ease", "inout")
        if t <= solved[0][0] or len(solved) == 1:
            return solved[0][1]
        for (t0, a), (t1, b) in zip(solved, solved[1:]):
            if t <= t1:
                u = ease((t - t0) / max(t1 - t0, 1e-6), kind)
                out = {k: lerp(a[k], b[k], u) for k in ("loc", "look", "fstop", "focus")}
                # zoom evenly in field of view, not in focal length
                fa = a["fov"] or 2 * math.degrees(math.atan(18.0 / a["focal"]))
                fb = b["fov"] or 2 * math.degrees(math.atan(18.0 / b["focal"]))
                out["fov"] = lerp(fa, fb, u)
                out["focal"] = None
                return out
        return solved[-1][1]

    def set_camera(cfg, c, size):
        cam = house_camera(w)
        cc = cam.get_editor_property("camera_component")
        cam.set_actor_location_and_rotation(unreal.Vector(*c["loc"]), look_rot(c["loc"], c["look"]), False, True)
        fov = c.get("fov") or 2 * math.degrees(math.atan(18.0 / c["focal"]))
        cc.set_editor_property("field_of_view", fov)
        cc.set_editor_property("aspect_ratio", size[0] / size[1])
        cc.set_editor_property("constrain_aspect_ratio", True)
        if cfg.get("keep_pp"):
            # the game's own look: StagePost is manual exposure with physical camera exposure, so the f-stop sets
            # the brightness too (f/16 came out four stops dark); keep StageCamera's own f/2.8 and bias 5.1
            return
        pp = cc.get_editor_property("post_process_settings")
        for k, v in (("depth_of_field_fstop", c["fstop"]), ("depth_of_field_min_fstop", 0.7),
                     ("depth_of_field_focal_distance", c["focus"]), ("depth_of_field_sensor_width", 36.0)):
            pp.set_editor_property("override_" + k, True)
            pp.set_editor_property(k, float(v))
        for k, v in cfg.get("camera", {}).get("pp", {}).items():
            pp.set_editor_property("override_" + k, True)
            pp.set_editor_property(k, v)
        for k, v in cfg.get("pp", {}).items():
            pp.set_editor_property("override_" + k, True)
            pp.set_editor_property(k, v)
        cc.set_editor_property("post_process_settings", pp)
        cc.set_editor_property("post_process_blend_weight", 1.0)

    def set_lights(cfg, t):
        s = state()
        lights = level_lights(w)
        dim = dict(cfg.get("dim", {}))
        if cfg.get("dim_keys"):
            labels = set()
            for _, d in cfg["dim_keys"]:
                labels |= set(d)
            for label in labels:
                ks = [[k[0], k[1].get(label, dim.get(label, 1.0))] for k in cfg["dim_keys"]]
                dim[label] = keyed(ks, t, cfg.get("dim_ease", "inout"))
        for label, k in dim.items():
            if label in lights:
                lights[label].get_component_by_class(unreal.LightComponent).set_intensity(s["dim"][label] * float(k))

    def set_prop(cfg, bots, t):
        pp = cfg.get("prop_path")
        if not pp:
            return
        props = {str(p.get_editor_property("PropName")): p for p in actors(w, "BP_Prop_C")}
        p = props.get(pp["prop"])
        if p is None:
            return
        a, b = pp["from"], pp["to"]
        t0, t1 = float(pp["t0"]), float(pp["t1"])
        fall = float(pp.get("fall", 0.3))
        if t < t0:
            pos = a
        elif t > t1:
            rest = pp.get("rest", b)
            u = min(1.0, (t - t1) / fall)
            pos = [b[i] + (rest[i] - b[i]) * u for i in range(2)] + [b[2] + (rest[2] - b[2]) * u * u]
        else:
            u = (t - t0) / (t1 - t0)
            pos = [a[i] + (b[i] - a[i]) * u for i in range(3)]
            pos[2] += float(pp.get("height", 80)) * 4 * u * (1 - u)
        spin = float(pp.get("spin", 0)) * max(0.0, min(t, t1 + fall) - t0)
        p.set_actor_location_and_rotation(unreal.Vector(*pos), unreal.Rotator(roll=0.0, pitch=spin, yaw=float(pp.get("yaw", 0))), False, True)

    def plate(name):
        cfg = resolve(name, plates, cover)
        fps = int(cfg.get("fps", 60))
        n = int(round(float(cfg["seconds"]) * fps))
        size = tuple(cfg.get("size", [1920, 1080]))
        d = OUT + "/" + (name if not preview else "preview")
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(d):
            if f.endswith(".png") and (not preview or f.startswith(name + "_")):
                os.remove(d + "/" + f)
        keep = None
        if preview == "run":
            keep = {n // 2, n // 2 + 1, n // 2 + 2, n // 2 + 3}   # four frames in a row, to see what moves frame to frame
        elif preview:
            keep = {0, n // 2, n - 1}
        bots = robots(w)
        unreal.GameplayStatics.set_game_paused(w, False)
        stage_static(cfg, bots)
        cam_xy = (cfg.get("camera_keys") or [cfg.get("camera", {})])[0].get("loc", [-1050, 0])
        if isinstance(cam_xy, str):
            cam_xy = [-1050, 0]
        # warm-up: stepped ticks with the frame-0 pose, then the emotes that start "on"
        holds = emote_holds()
        cur = {}   # persona -> [emote id, game time it was last called]
        for pid, r in cfg.get("robots", {}).items():
            if r.get("emote"):
                bots[pid].call_method("Emote", (r["emote"],))
                cur[pid] = [r["emote"], -float(cfg.get("warmup", 0.8))]
        warm = int(round(float(cfg.get("warmup", 0.8)) * fps))
        fired = set()
        settle = int(cfg.get("settle", 3))
        t_start = time.time()
        log("%s: %d frames, %d warm-up ticks" % (name, n, warm))
        for k in range(-warm, n):
            t = k / float(fps)
            # One world tick of 1/fps. Wait until the world's clock has really moved: after a HighResShot, Slate's
            # post-tick came round again before the world had ticked, and counting post-ticks alone froze every face
            # and gesture after frame 0 (the camera, which this script moves itself, still moved).
            wt0 = unreal.GameplayStatics.get_time_seconds(w)
            unreal.GameplayStatics.set_game_paused(w, False)
            for _ in range(120):
                yield ticks(1)
                if unreal.GameplayStatics.get_time_seconds(w) > wt0 + 1e-6:
                    break
            unreal.GameplayStatics.set_game_paused(w, True)
            moved = unreal.GameplayStatics.get_time_seconds(w) - wt0
            if abs(moved - 1.0 / fps) > 0.25 / fps:
                log("%s: frame %d: the world moved %.4f s, not %.4f" % (name, k, moved, 1.0 / fps))
            if k in (-warm, 0, 1, 2):
                log("%s: step %d, world delta %.4f s" % (name, k, unreal.GameplayStatics.get_world_delta_seconds(w)))
            for pid, r in cfg.get("robots", {}).items():
                for i, (te, emo) in enumerate(r.get("emote_at", [])):
                    if t >= te and (pid, i) not in fired:
                        fired.add((pid, i))
                        bots[pid].call_method("Emote", (emo,))
                        cur[pid] = [emo, t]
            # An emote relaxes to neutral after its "hold" (emotes.json); call it again just before, so the face
            # holds for the whole plate (its gesture plays again). "keep": false lets it relax.
            for pid, (emo, t_called) in list(cur.items()):
                r = cfg.get("robots", {}).get(pid, {})
                if r.get("keep", True) and emo != "neutral" and t - t_called >= holds.get(emo, 2.85) - 0.5 / fps:
                    bots[pid].call_method("Emote", (emo,))
                    cur[pid] = [emo, t]
            if cfg.get("debug") in bots and k % 6 == 0:
                b = bots[cfg["debug"]]
                log("%s: dbg k=%d EmOn=%s EmUntil=%.2f Clock=%.2f FEyeH=%.2f" % (name, k, b.get_editor_property("EmOn"),
                    b.get_editor_property("EmUntil"), b.get_editor_property("Clock"), b.get_editor_property("FEyeH")))
            locs = place_robots(cfg, bots, max(t, 0.0), cam_xy)
            set_lights(cfg, max(t, 0.0))
            set_prop(cfg, bots, max(t, 0.0))
            set_camera(cfg, camera_at(cfg, locs, max(t, 0.0)), size)
            if k == -1 and keep is None:
                # A throwaway shot: the first HighResShot of a plate came out different from the rest (push_in's
                # frame 0 changed 1.1 grey levels to frame 1, where the next frames change 0.05).
                tmp = "%s/warm.png" % d
                unreal.SystemLibrary.execute_console_command(w, "HighResShot %dx%d filename=%s" % (size[0], size[1], tmp))
                t0 = time.time()
                while not (os.path.exists(tmp) and os.path.getsize(tmp) > 0) and time.time() - t0 < 30:
                    yield ("secs", 0.02)
                yield ("secs", 0.3)
                try:
                    os.remove(tmp)
                except OSError:
                    pass
            if k < 0 or (keep is not None and k not in keep):
                continue
            yield ticks(settle)
            png = ("%s/f_%05d.png" % (d, k)) if keep is None else ("%s/%s_%05d.png" % (d, name, k))
            unreal.SystemLibrary.execute_console_command(w, "HighResShot %dx%d filename=%s" % (size[0], size[1], png))
            t0 = time.time()
            while not (os.path.exists(png) and os.path.getsize(png) > 0):
                if time.time() - t0 > 30:
                    log("%s: frame %d timed out" % (name, k))
                    break
                yield ("secs", 0.02)
            if k % 60 == 0:
                log("%s: frame %d/%d, %.2f s a frame" % (name, k, n, (time.time() - t_start) / (k + 1)))
        # the last PNG may still be writing
        yield ("secs", 1.0)
        log("%s: done, %d frames in %.0f s" % (name, n, time.time() - t_start))

    def script():
        for name in names:
            try:
                yield from plate(name)
            except Exception as e:
                log("%s: error %s: %s" % (name, type(e).__name__, e))
        restore(w)
        log("all done: %s" % names)

    co = script()

    def tick(dt):
        st["tick"] += 1
        if st["tick"] < st["wake_tick"] or time.time() < st["wake_t"]:
            return
        try:
            r = next(co)
            if r[0] == "ticks":
                st["wake_tick"] = st["tick"] + int(r[1])
                st["wake_t"] = 0.0
            else:
                st["wake_t"] = time.time() + float(r[1])
        except StopIteration:
            unreal.unregister_slate_post_tick_callback(state()["h"])
            state()["h"] = None
        except Exception as e:
            log("error %s: %s" % (type(e).__name__, e))
            unreal.unregister_slate_post_tick_callback(state()["h"])
            state()["h"] = None
            restore(w)

    state()["h"] = unreal.register_slate_post_tick_callback(tick)
    log("started %s" % names)


def main(argv):
    if not argv or argv[0] == "stop":
        stop()
        return
    if argv[0] in ("preview", "previewrun"):
        run(argv[1:], preview=True if argv[0] == "preview" else "run")
        return
    run(argv)


main(sys.argv[1:])
