"""Editor Python: plays a show by hand in PIE, one command at a time, and logs what the screen shows (T113).

    py "<repo>/Docs/ItchMedia/tools/play_show.py" start <session dir> [mute] [shots]
    py "<repo>/Docs/ItchMedia/tools/play_show.py" stop
    py "<repo>/Docs/ItchMedia/tools/play_show.py" mute|unmute

The person (or an agent) plays: play_cli.py waits until the game needs a move, prints what the AIs said, and drops a
command file; this script, on a Slate post-tick callback, reads it and plays it through the game's own functions,
as T133's checker and look_show.py do. It saves no asset and clicks Play only on a command that says so.

"mute" pushes a run-time sound mix (made in Python, never saved) that sets the music's sound class, SC_Music, to
volume 0 in the PIE world: every music loop is silent, and the voices (SC_Voice), the props, applause, laughs, drum
roll, stings and UI sounds (SC_Effects) play as before. "unmute" pops it. Stopping PIE drops it too.

<session dir>/drive/ holds:
    state.json     what the screen shows now (rewritten every 0.5 s): the header, the turn line, whether I can type,
                   the ballot, the card (role, want, director's note clue), the builder's chips, the frame rate
    events.jsonl   every change, stamped with time.time(): the header, banner, result, stamp, ballot, end screen, and
                   each speech bubble ("say" when a line appears, with its exact on-screen words; "typed" when it is
                   fully typed; "gone" when it fades). The recordings' sync files use the same clock.
    cmd/NNN.json   commands, done in order; each gets NNN.done.json with its result
<session dir>/shots/ holds `shot showui` PNGs (the PIE window with Unreal's frame: crop x 3, y 36, 1920 x 1080), taken
on a "shot" command and, with "shots", on their own at the moments a screenshot may want (a bubble fully typed, the
stamp landed, Scene Prep's props in the air, the end screen). Each is listed in events.jsonl ("shot"). Leave "shots"
off while record.py records: each `shot showui` freezes the PIE picture for 0.2 to 0.3 s (11 to 17 frames at 60 fps),
a visible hitch in the footage; record.py's 4:4:4 .video.mkv gives stills that are nearly as good.

Commands (JSON objects, "do" is the verb):
    {"do": "title", "tips": false, "timer": "off"}      the title's Stagehand tips and Turn timer toggles
    {"do": "free"}                                        Test for Free
    {"do": "play", "confirm": "PLAY"}                     Play (the real AIs, on our relay: it costs money)
    {"do": "start"}                                       Scene Prep's Start (BP_Show.StartFromPrep)
    {"do": "act", "verb": "throw", "item": "dino egg", "target": "OpenAI", "text": "...", "face": "angry"}
                                                          a scene turn: verb move|look|grab|throw|give|around|none
    {"do": "say", "text": "..."}                          Free Talk, a last word, a reaction
    {"do": "pass"}
    {"do": "vote", "i": 2, "reason": "..."}               the ballot's ticket i (0-based, left to right), then the reason
    {"do": "continue"}                                    See the results
    {"do": "shot", "name": "x"}
    {"do": "eval", "code": "..."}                         editor Python, with S (this script's state) and W (the world)
"""
import json
import os
import sys
import time

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..")).replace("\\", "/")
SHOTDIR = ROOT + "/Saved/Screenshots/WindowsEditor"
PROVIDER = {"visionary": "OpenAI", "worrier": "Anthropic", "overclocker": "SpaceXAI", "copycat": "Meta", "human": "You"}
SPEAK_PHASES = ("THE SCENE", "FREE TALK", "LAST WORD", "REACTIONS", "THE CUT", "THE REVEAL")


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def mute(on):
    w = world()
    if w is None:
        return "no PIE world"
    mix = getattr(unreal, "_nhos_mix", None)
    if on:
        if mix is None:
            mix = unreal.SoundMix()
            unreal._nhos_mix = mix
        sc = unreal.load_asset("/Game/NHOS/Audio/SC_Music")
        # The game pushes no sound mix of its own, so clearing first keeps exactly one push of ours.
        unreal.GameplayStatics.clear_sound_mix_modifiers(w)
        unreal.GameplayStatics.set_sound_mix_class_override(w, mix, sc, 0.0, 1.0, 0.0, True)
        unreal.GameplayStatics.push_sound_mix_modifier(w, mix)
        return "music muted"
    unreal.GameplayStatics.clear_sound_mix_modifiers(w)
    return "music back"


def stop():
    h = getattr(unreal, "_nhos_play_h", None)
    if h is not None:
        unreal.unregister_slate_post_tick_callback(h)
        unreal._nhos_play_h = None


def start(session, want_mute, auto_shots=False):
    stop()
    D = session.replace("\\", "/").rstrip("/")
    os.makedirs(D + "/drive/cmd", exist_ok=True)
    os.makedirs(D + "/shots", exist_ok=True)
    S = {"D": D, "show": None, "stage": None, "bots": {}, "last": {}, "bub": {}, "co": None, "wake": 0.0,
         "shots": [], "cur": None, "nshot": 0, "pending": [], "state_at": 0.0, "fps": [], "err": 0,
         "cmd_done": set(), "cmd_at": 0.0, "stamp_full": False, "mute": want_mute, "muted": False,
         "hdr_at": time.time(), "seat_name": [], "seat_label": [], "auto_shots": auto_shots}
    unreal._nhos_play = S
    # Commands already in the folder belong to an earlier run of this script: never play them again.
    S["cmd_done"] = set(f for f in os.listdir(D + "/drive/cmd") if f.endswith(".json"))

    def ev(k, v=None, **extra):
        rec = {"t": round(time.time(), 3), "k": k}
        if v is not None:
            rec["v"] = v
        rec.update(extra)
        with open(D + "/drive/events.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    S["ev"] = ev

    def find():
        w = world()
        if not w:
            return False
        acts = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
        for a in acts:
            n = a.get_class().get_name()
            if n == "BP_Show_C":
                S["show"] = a
                S["stage"] = a.get_editor_property("Stage")
            elif n == "BP_Robot_C":
                S["bots"][str(a.get_editor_property("PersonaId"))] = a
        return S["show"] is not None and S["stage"] is not None and len(S["bots"]) == 5

    def W(name):
        return S["stage"].get_editor_property(name)

    def txt(name):
        try:
            return str(W(name).get_text())
        except Exception:
            return ""

    def vis(name):
        try:
            return W(name).is_visible()
        except Exception:
            return False

    def uws(cls):
        return [u for u in unreal.WidgetLibrary.get_all_widgets_of_class(world(), unreal.UserWidget, False)
                if u.get_class().get_name() == cls and u.is_in_viewport()]

    def endscreen():
        try:
            e = S["show"].get_editor_property("EndScreen")
            return e is not None and e.is_in_viewport()
        except Exception:
            return False

    def seats():
        try:
            S["seat_name"] = [str(x) for x in S["show"].get_editor_property("SeatName")]
            S["seat_label"] = [str(x) for x in S["show"].get_editor_property("SeatLabel")]
        except Exception:
            pass

    def label_of(value):
        if value in S["seat_name"]:
            return S["seat_label"][S["seat_name"].index(value)]
        return value

    def value_of(label):
        lo = label.lower().lstrip("@")
        for n, l in zip(S["seat_name"], S["seat_label"]):
            if l.lower() == lo or n.lower() == lo:
                return n
        return label

    def chips():
        ab = W("ActionBuilder")
        try:
            ch = [str(c) for c in ab.get_editor_property("Choices")]
            ro = [str(r) for r in ab.get_editor_property("ChipRole")]
            return [{"i": i, "value": c, "label": label_of(c), "role": r} for i, (c, r) in enumerate(zip(ch, ro))]
        except Exception:
            return []

    def refresh_bots():
        # The show gives each robot its persona when a show starts (the seats change), so read it again often.
        for a in list(S["bots"].values()):
            try:
                pid = str(a.get_editor_property("PersonaId"))
            except Exception:
                continue
            S["bots"][pid] = a
        S["bots"] = {str(a.get_editor_property("PersonaId")): a for a in set(S["bots"].values())}

    def bubble(pid):
        b = S["bots"].get(pid)
        try:
            bw = b.get_editor_property("BubbleW")
        except Exception:
            bw = None
        if bw is None:
            return None
        try:
            box = bw.get_editor_property("BubbleBox")
            on = box.is_visible() and box.get_render_opacity() > 0.05
            sp = bw.get_editor_property("SpeechText")
            speech = str(sp.get_text()) if sp.is_visible() else ""
            act = bw.get_editor_property("ActionText")
            action = str(act.get_text()) if act.is_visible() else ""
            ld = bw.get_editor_property("LeadText")
            lead = str(ld.get_text()) if ld.is_visible() else ""
            try:
                shown = str(bw.get_editor_property("SpeechShown").get_text())
            except Exception:
                shown = speech
            dots = False
            try:
                dots = bw.get_editor_property("DotsBox").is_visible()
            except Exception:
                pass
            return {"on": on, "speech": speech, "action": action, "lead": lead, "shown": shown, "dots": dots}
        except Exception:
            return None

    def shot(name, delay=0.0, auto=True):
        if S["nshot"] >= 400 or (auto and not S["auto_shots"]):
            return
        S["pending"].append((time.time() + delay, name))

    def pump_shots():
        now = time.time()
        due = [p for p in S["pending"] if p[0] <= now]
        for p in due:
            S["pending"].remove(p)
            S["nshot"] += 1
            S["shots"].append("%03d_%s" % (S["nshot"], p[1]))
        if S["cur"] is None:
            if not S["shots"]:
                return
            name = S["shots"].pop(0)
            before = set(os.listdir(SHOTDIR)) if os.path.isdir(SHOTDIR) else set()
            unreal.SystemLibrary.execute_console_command(world(), "shot showui")
            S["cur"] = (name, before, now)
            ev("shot", name, hdr=S["last"].get("hdr"))
            return
        name, before, t = S["cur"]
        new = [f for f in (os.listdir(SHOTDIR) if os.path.isdir(SHOTDIR) else []) if f not in before and f.lower().endswith(".png")]
        for f in new:
            p = SHOTDIR + "/" + f
            try:
                if os.path.getsize(p) > 0 and now - os.path.getmtime(p) > 0.4:
                    os.replace(p, D + "/shots/" + name + ".png")
                    S["cur"] = None
                    return
            except OSError:
                pass
        if now - t > 8.0:
            ev("shot_failed", name)
            S["cur"] = None

    def monitor():
        hdr = txt("PhaseHeader")
        banner = ""
        try:
            b = W("EventBanner")
            if b.is_visible() and b.get_render_opacity() > 0.05:
                banner = txt("BannerText")
        except Exception:
            pass
        stamp = ""
        stamp_op = 0.0
        try:
            sf = W("StampFrame")
            if sf.is_visible():
                stamp = txt("StampText")
                stamp_op = sf.get_render_opacity()
        except Exception:
            pass
        cur = {
            "hdr": hdr, "turn": txt("TurnText"), "result": txt("ResultText") if vis("ResultText") else "",
            "banner": banner, "can": bool(S["stage"].get_editor_property("LastCanType")), "ballot": vis("VoteRow"),
            "end": endscreen(), "cont": vis("ContinueButton"), "start": vis("StartButton"), "stamp": stamp,
            "title": len(uws("WBP_Title_C")) > 0,
        }
        for k, v in cur.items():
            if S["last"].get(k) != v:
                ev(k, v)
                if k == "hdr":
                    S["hdr_at"] = time.time()
                    if v == "SCENE PREP":
                        for d in (0.6, 1.2, 1.8, 2.6, 4.0):
                            shot("prep", d)
                    elif v == "THE REVEAL":
                        shot("reveal", 2.5)
                        shot("reveal", 6.0)
                if k == "banner" and v:
                    shot("banner", 0.5)
                if k == "result" and v:
                    shot("result", 0.4)
                if k == "ballot" and v:
                    shot("ballot", 1.0)
                if k == "stamp":
                    S["stamp_full"] = False
                if k == "end" and v:
                    for d in (2.5, 5.0, 8.0):
                        shot("end", d)
                if k == "title" and v:
                    shot("title", 3.0)
        if stamp and stamp_op > 0.98 and not S["stamp_full"]:
            S["stamp_full"] = True
            ev("stamp_full", stamp)
            shot("stamp", 0.3)
            shot("stamp", 1.0)
        S["last"] = cur
        for pid in list(S["bots"]):
            b = bubble(pid)
            prov = PROVIDER.get(pid, pid)
            akey = S["bots"][pid].get_name()
            old = S["bub"].get(akey) or {}
            if b is None:
                continue
            key = (b["speech"], b["action"], b["lead"])
            if b["on"] and (key != old.get("key") or not old.get("on")) and (b["speech"] or b["action"]):
                ev("say", prov, speech=b["speech"], action=b["action"], lead=b["lead"], hdr=hdr)
                old = {"key": key, "on": True, "typed": False}
            if b["on"] and not old.get("typed") and b["speech"] and b["shown"] == b["speech"]:
                old["typed"] = True
                ev("typed", prov, speech=b["speech"], hdr=hdr)
                if hdr in SPEAK_PHASES:
                    shot("line_%s" % prov, 0.15)
            if b["dots"] and not old.get("dots"):
                ev("dots", prov, hdr=hdr)
            old["dots"] = b["dots"]
            if not b["on"] and old.get("on"):
                ev("gone", prov)
                old["on"] = False
                old["key"] = None
            old["prov"] = prov
            S["bub"][akey] = old

    def write_state():
        st = dict(S["last"])
        st["t"] = time.time()
        fps = S["fps"][-120:]
        st["fps"] = round(len(fps) / max(sum(fps), 1e-6), 1) if fps else 0
        st["fps_min"] = round(1.0 / max(fps), 1) if fps else 0
        for k in ("RoleText", "WantText", "NoteText", "ClueText", "SceneTitle", "PropsText", "PlacesText", "YouAre", "MeText",
                  "VotePrompt", "HintLabel"):
            st[k] = txt(k) if vis(k) else ""
        st["votes"] = [txt("VoteLbl%d" % i) for i in range(4) if vis("VoteBtn%d" % i)]
        try:
            ab = W("ActionBuilder")
            st["builder_on"] = bool(ab.call_method("IsOn"))
        except Exception:
            st["builder_on"] = None
        st["chips"] = chips() if st.get("can") and S["last"].get("hdr") == "THE SCENE" else []
        try:
            ab = W("ActionBuilder")
            st["picked"] = {"verb": str(ab.get_editor_property("Verb")), "item": str(ab.get_editor_property("Item")),
                            "target": label_of(str(ab.get_editor_property("Target")))}
        except Exception:
            pass
        st["seats"] = dict(zip(S["seat_name"], S["seat_label"]))
        st["bubbles"] = {b.get("prov"): (b.get("key") or [None])[0] for b in S["bub"].values() if b.get("on")}
        st["muted"] = S["muted"]
        st["tick_ms"] = round(S.get("tick_ms", 0.0), 2)
        st["shots_pending"] = len(S["shots"]) + len(S["pending"])
        tmp = D + "/drive/state.json.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(st, f, ensure_ascii=False, indent=1)
        try:
            os.replace(tmp, D + "/drive/state.json")
        except OSError:
            pass  # play_cli.py is reading it; the next write comes in 0.5 s

    # --- commands ---
    def call(obj, name, args=()):
        try:
            return obj.call_method(name, args) if args else obj.call_method(name)
        except Exception as e:
            ev("call_error", name, err=str(e).splitlines()[0][:200])
            return None

    def typed(text):
        W("InputBox").set_text(unreal.Text(text))
        try:
            S["stage"].call_method("SpeechChanged", (text,))
        except Exception:
            try:
                S["stage"].call_method("SpeechChanged", (unreal.Text(text),))
            except Exception as e:
                ev("call_error", "SpeechChanged", err=str(e)[:200])

    def submit(text):
        typed(text)
        call(S["stage"], "SubmitInput")

    def title_widget():
        t = uws("WBP_Title_C")
        return t[0] if t else None

    def click(widget, name):
        widget.get_editor_property(name).get_editor_property("on_clicked").broadcast()

    def do_title(c):
        t = title_widget()
        if t is None:
            return "no title"
        sh = S["show"].get_editor_property("Stagehand")
        out = []
        if "tips" in c:
            on = bool(sh.call_method("TipsNext"))
            if on != bool(c["tips"]):
                click(t, "TipsButton")
            yield 0.3
            out.append("tips=%s" % bool(sh.call_method("TipsNext")))
        if "timer" in c:
            for _ in range(3):
                m = str(sh.call_method("TimerMode"))
                if m == c["timer"]:
                    break
                click(t, "TimeButton")
                yield 0.3
            out.append("timer=%s" % str(sh.call_method("TimerMode")))
        return " ".join(out)

    def do_act(c):
        ab = W("ActionBuilder")
        seats()
        verb = c.get("verb", "none")
        call(ab, "PickVerb", (verb,))
        yield 0.5
        if c.get("item"):
            want = c["item"].lower()
            cur = str(ab.get_editor_property("Item")).lower()
            if cur != want:
                hit = [x for x in chips() if x["role"] == "item" and x["value"].lower() == want] or \
                      [x for x in chips() if x["role"] == "item" and want in x["value"].lower()]
                if not hit and not c.get("target"):
                    # move and look take a place or an actor as their target: accept it as "item" too
                    c = dict(c, target=c["item"])
                elif not hit:
                    return "no item chip %r in %s" % (c["item"], chips())
                else:
                    call(ab, "ChipClicked", (hit[0]["i"],))
                    yield 0.5
        if c.get("target"):
            want = value_of(c["target"]).lower()
            cur = str(ab.get_editor_property("Target")).lower()
            if cur != want:
                hit = [x for x in chips() if x["role"] == "target" and x["value"].lower() == want] or \
                      [x for x in chips() if x["role"] == "target" and want in x["value"].lower()]
                if not hit:
                    return "no target chip %r in %s" % (c["target"], chips())
                call(ab, "ChipClicked", (hit[0]["i"],))
                yield 0.5
        typed(c.get("text", ""))
        yield float(c.get("hold", 1.2))
        if c.get("dry"):
            return "built (dry)"
        call(S["stage"], "SubmitInput")
        yield 0.5
        return "sent, can=%s" % bool(S["stage"].get_editor_property("LastCanType"))

    def do_say(c):
        typed(c.get("text", ""))
        yield float(c.get("hold", 1.0))
        call(S["stage"], "SubmitInput")
        yield 0.5
        return "sent, can=%s" % bool(S["stage"].get_editor_property("LastCanType"))

    def do_vote(c):
        submit("#vote %d" % int(c["i"]))
        yield float(c.get("hold", 1.5))
        if c.get("reason"):
            typed(c["reason"])
            yield 1.0
            call(S["stage"], "SubmitInput")
            yield 0.5
        return "voted %d" % int(c["i"])

    def run_cmd(c):
        d = c.get("do")
        if d == "title":
            return (yield from do_title(c))
        if d == "free":
            t = title_widget()
            if t is None:
                return "no title"
            click(t, "FreeButton")
            return "clicked Test for Free"
        if d == "play":
            if c.get("confirm") != "PLAY":
                return "refused: no confirm"
            t = title_widget()
            if t is None:
                return "no title"
            if not t.get_editor_property("PlayButton").get_is_enabled():
                return "Play is greyed out"
            click(t, "PlayButton")
            ev("play_clicked")
            return "clicked Play"
        if d == "start":
            call(S["show"], "StartFromPrep")
            return "started"
        if d == "act":
            return (yield from do_act(c))
        if d == "say":
            return (yield from do_say(c))
        if d == "pass":
            submit("")
            yield 0.3
            return "passed"
        if d == "vote":
            return (yield from do_vote(c))
        if d == "continue":
            click(S["stage"], "ContinueButton")
            return "clicked See the results"
        if d == "shot":
            shot(c.get("name", "cmd"), auto=False)
            return "queued"
        if d == "mute":
            S["mute"] = bool(c.get("on", True))
            S["muted"] = False
            return mute(S["mute"])
        if d == "eval":
            env = {"S": S, "W": world(), "unreal": unreal, "out": []}
            exec(c["code"], env)
            return env["out"]
        return "unknown command %r" % d

    def next_cmd():
        cdir = D + "/drive/cmd"
        names = sorted(f for f in os.listdir(cdir) if f.endswith(".json") and not f.endswith(".done.json"))
        for f in names:
            if f in S["cmd_done"]:
                continue
            S["cmd_done"].add(f)
            try:
                with open(cdir + "/" + f, encoding="utf-8") as fh:
                    return f, json.load(fh)
            except Exception as e:
                return f, {"do": "bad", "err": str(e)}
        return None, None

    def cmd_loop():
        while True:
            f, c = next_cmd()
            if f is None:
                yield 0.25
                continue
            ev("cmd", c.get("do"), cmd=c)
            try:
                res = yield from run_cmd(c)
            except Exception as e:
                res = "error %s: %s" % (type(e).__name__, e)
            ev("cmd_done", c.get("do"), res=res)
            with open(D + "/drive/cmd/" + f[:-5] + ".done.json", "w", encoding="utf-8") as fh:
                json.dump({"cmd": c, "result": res, "t": time.time()}, fh, ensure_ascii=False)

    S["co"] = cmd_loop()

    def tick(dt):
        t_in = time.perf_counter()
        try:
            tick_body(dt)
        finally:
            S["tick_ms"] = 0.95 * S.get("tick_ms", 0.0) + 0.05 * (time.perf_counter() - t_in) * 1000.0

    def tick_body(dt):
        try:
            S["fps"].append(dt)
            if len(S["fps"]) > 600:
                del S["fps"][:300]
            if S["show"] is None or not S["bots"]:
                if not find():
                    return
                seats()
                ev("found", [PROVIDER.get(p, p) for p in S["bots"]])
            if S["mute"] and not S["muted"]:
                ev("mute", mute(True))
                S["muted"] = True
            monitor()
            pump_shots()
            now = time.time()
            if now - S["state_at"] > 0.5:
                S["state_at"] = now
                if not S["seat_name"] or S["last"].get("hdr") in ("SCENE PREP", "NO HUMANS ON SET"):
                    seats()
                refresh_bots()
                write_state()
            if now >= S["wake"]:
                S["wake"] = now + float(next(S["co"]) or 0.0)
        except Exception as e:
            S["err"] += 1
            if S["err"] <= 50:
                ev("error", "%s: %s" % (type(e).__name__, e))
            if S["err"] > 2000:
                stop()
                ev("stopped", "too many errors")

    unreal._nhos_play_h = unreal.register_slate_post_tick_callback(tick)
    ev("started", D, mute=want_mute)


def main(argv):
    verb = argv[0] if argv else "start"
    if verb == "stop":
        stop()
    elif verb == "mute":
        mute(True)
    elif verb == "unmute":
        mute(False)
    else:
        start(argv[1], "mute" in argv[2:], "shots" in argv[2:])


main(sys.argv[1:])
