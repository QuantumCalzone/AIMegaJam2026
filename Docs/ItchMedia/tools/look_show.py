"""Editor Python: plays one Test for Free show by hand in PIE and screenshots every phase (T113's look).

    py "<repo>/Docs/ItchMedia/tools/look_show.py" run     PIE running in a floating window, on the title screen
    py "<repo>/Docs/ItchMedia/tools/look_show.py" stop    stops it early

It clicks only Test for Free (WBP_Title.FreeButton), never Play or the key screen, and saves no asset. It plays as a
person would through the game's own functions: StartFromPrep at Scene Prep; a grab, a throw and a typed line in
the scene's three turns (WBP_ActionBuilder.PickVerb and ChipClicked, then WBP_Stage.SubmitInput); one typed line
and then passes in Free Talk; a vote for the first ballot ticket with a reason; a pass at its reaction; and
See the results at the reveal. Every change of header, banner, result line or ballot, every prop in flight and
every 5 s of a scene or Free Talk gets a `shot showui` (the PIE window with its UI), moved to
Saved/ItchMedia/look/NNN_<what>.png, with a log in Saved/ItchMedia/look/driver.log.

A `shot showui` holds Unreal's own window frame: crop x 3, y 36, 1920 x 1080 for a clean frame. Based on
T133's checker driver. A call into Blueprint that logs a script error raises in Python (StartFromPrep does in a
checkout with no Local/switches.json, though the scene starts), so every call is wrapped.
"""
import unreal, time, os, json, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")).replace("\\", "/")
OUT = ROOT + "/Saved/ItchMedia/look"
SHOTDIR = ROOT + "/Saved/Screenshots/WindowsEditor"
LOG = OUT + "/driver.log"
arg = sys.argv[1] if len(sys.argv) > 1 else "run"
os.makedirs(OUT, exist_ok=True)


def log(msg):
    t0 = getattr(unreal, "_t113_t0", time.time())
    with open(LOG, "a", encoding="utf-8") as f:
        f.write("%7.1f %s\n" % (time.time() - t0, msg))


if arg == "stop":
    h = getattr(unreal, "_t113_handle", None)
    if h is not None:
        unreal.unregister_slate_post_tick_callback(h)
        unreal._t113_handle = None
    log("STOP by hand")
else:
    h = getattr(unreal, "_t113_handle", None)
    if h is not None:
        unreal.unregister_slate_post_tick_callback(h)
    unreal._t113_t0 = time.time()
    S = {"show": None, "stage": None, "last": {}, "shots": [], "cur": None, "err": 0, "co": None, "wake": 0.0,
         "n": 0, "fly_shots": 0, "fly_last": 0.0, "periodic": 0.0, "mon": False}

    def world():
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()

    def find():
        w = world()
        if not w:
            return False
        for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
            if a.get_class().get_name() == "BP_Show_C":
                S["show"] = a
                S["stage"] = a.get_editor_property("Stage")
                S["props"] = [p for p in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
                              if p.get_class().get_name() == "BP_Prop_C"]
                return S["stage"] is not None
        return False

    def uws(cls):
        return [u for u in unreal.WidgetLibrary.get_all_widgets_of_class(world(), unreal.UserWidget, False)
                if u.get_class().get_name() == cls and u.is_in_viewport()]

    def W(name):
        return S["stage"].get_editor_property(name)

    def txt(name):
        return str(W(name).get_text())

    def vis(name):
        return W(name).is_visible()

    def hdr():
        return txt("PhaseHeader")

    def turn():
        return txt("TurnText")

    def result():
        return txt("ResultText") if vis("ResultText") else ""

    def banner():
        b = W("EventBanner")
        return txt("BannerText") if (b.is_visible() and b.get_render_opacity() > 0.05) else ""

    def cantype():
        return bool(S["stage"].get_editor_property("LastCanType"))

    def ballot():
        return vis("VoteRow")

    def endscreen():
        try:
            e = S["show"].get_editor_property("EndScreen")
            return e is not None and e.is_in_viewport()
        except Exception:
            return False

    def flying():
        for p in S.get("props", []):
            try:
                if p.get_editor_property("Flying"):
                    return p
            except Exception:
                pass
        return None

    def shot(name):
        S["n"] += 1
        S["shots"].append("%03d_%s" % (S["n"], name))

    def pump_shots():
        now = time.time()
        if S["cur"] is None:
            if not S["shots"]:
                return
            name = S["shots"].pop(0)
            before = set(os.listdir(SHOTDIR)) if os.path.isdir(SHOTDIR) else set()
            unreal.SystemLibrary.execute_console_command(world(), "shot showui")
            S["cur"] = (name, before, now)
            try:
                st = "hdr=%s | turn=%s | result=%s | banner=%s" % (hdr(), turn(), result(), banner())
            except Exception as e:
                st = str(e)
            log("SHOT %s | %s" % (name, st))
            return
        name, before, t = S["cur"]
        new = [f for f in (os.listdir(SHOTDIR) if os.path.isdir(SHOTDIR) else []) if f not in before and f.lower().endswith(".png")]
        for f in new:
            p = SHOTDIR + "/" + f
            try:
                if os.path.getsize(p) > 0 and now - os.path.getmtime(p) > 0.4:
                    os.replace(p, OUT + "/" + name + ".png")
                    S["cur"] = None
                    return
            except OSError:
                pass
        if now - t > 8.0:
            log("SHOT FAILED %s" % name)
            S["cur"] = None

    def monitor():
        try:
            cur = {"hdr": hdr(), "turn": turn(), "result": result(), "banner": banner(), "can": cantype(), "ballot": ballot(),
                   "end": endscreen()}
        except Exception as e:
            return
        for k, v in cur.items():
            if S["last"].get(k) != v:
                log("CHG %s = %s" % (k, v))
                if k in ("hdr", "banner", "result", "ballot", "end") and v:
                    shot("chg_%s" % k)
        S["last"] = cur
        now = time.time()
        p = flying()
        if p is not None and now - S["fly_last"] > 1.5 and S["fly_shots"] < 12:
            S["fly_last"] = now
            S["fly_shots"] += 1
            shot("fly_%s" % p.get_editor_property("PropName"))
        if cur["hdr"] in ("THE SCENE", "FREE TALK", "REACTIONS", "LAST WORD") and now > S["periodic"] and S["n"] < 260:
            S["periodic"] = now + 5.0
            shot("p_%s" % cur["hdr"].replace(" ", "_").lower())

    # --- the script: a generator that yields seconds to sleep ---
    def until(pred, timeout=600.0):
        t = time.time()
        while not pred():
            if time.time() - t > timeout:
                log("TIMEOUT waiting")
                return False
            yield 0.0
        return True

    def shots_done():
        yield from until(lambda: S["cur"] is None and not S["shots"], 30)

    def call(obj, name, args=()):
        try:
            return obj.call_method(name, args) if args else obj.call_method(name)
        except Exception as e:
            log("call %s: %s" % (name, str(e).splitlines()[0][:200]))

    def submit(text):
        W("InputBox").set_text(unreal.Text(text))
        call(S["stage"], "SubmitInput")

    def typed(text):
        W("InputBox").set_text(unreal.Text(text))
        for a in (text, unreal.Text(text)):
            try:
                S["stage"].call_method("SpeechChanged", (a,))
                return
            except Exception as e:
                log("SpeechChanged %s: %s" % (type(a).__name__, e))

    def chips():
        ab = W("ActionBuilder")
        try:
            ch = list(ab.get_editor_property("Choices"))
            ro = list(ab.get_editor_property("ChipRole"))
            return [(i, str(c), str(r)) for i, (c, r) in enumerate(zip(ch, ro))]
        except Exception as e:
            log("chips: %s" % e)
            return []

    def builder(verb, item=True, target=True):
        ab = W("ActionBuilder")
        call(ab, "PickVerb", (verb,))
        yield 0.6
        ch = chips()
        log("chips after %s: %s" % (verb, ch))
        if item:
            items = [c for c in ch if c[2] == "item"]
            if items:
                call(ab, "ChipClicked", (items[0][0],))
                yield 0.6
        if target:
            ch = chips()
            tg = [c for c in ch if c[2] == "target"]
            log("targets: %s" % tg)
            if tg:
                call(ab, "ChipClicked", (tg[0][0],))
                yield 0.6

    def my_turn(n, t, plan):
        ok = yield from until(lambda: (hdr() == "THE SCENE" and cantype()) or endscreen(), 300)
        if endscreen():
            return
        yield 1.5
        log("scene %d turn %d open, plan=%s" % (n, t, plan))
        if plan == "grab":
            yield from builder("grab", item=True, target=False)
            typed("Mine now.")
        elif plan == "throw":
            yield from builder("throw", item=True, target=True)
            typed("Catch, if you are so smart.")
        else:
            typed("I am definitely a robot, beep.")
        yield 1.2
        shot("s%d_t%d_%s_built" % (n, t, plan))
        yield from shots_done()
        call(S["stage"], "SubmitInput")
        yield from until(lambda: not cantype(), 10)
        yield 0.8
        shot("s%d_t%d_%s_sent" % (n, t, plan))
        yield from shots_done()

    def scene(n):
        ok = yield from until(lambda: hdr() in ("SCENE PREP", "THE REVEAL") or endscreen(), 240)
        if endscreen() or not ok or hdr() == "THE REVEAL":
            return False
        yield 1.0
        shot("s%d_prep_a" % n)
        yield from shots_done()
        yield 3.0
        shot("s%d_prep_b" % n)
        yield from shots_done()
        yield 3.0
        shot("s%d_prep_c" % n)
        yield from shots_done()
        call(S["show"], "StartFromPrep")
        plans = ("grab", "throw", "words") if n == 1 else ("words", "grab", "throw")
        for t in (1, 2, 3):
            yield from my_turn(n, t, plans[t - 1])
            if endscreen():
                return False
        t0 = time.time()
        said = 0
        while not (ballot() and hdr() == "THE CUT"):
            if endscreen():
                return False
            if time.time() - t0 > 500:
                log("no ballot after 500 s")
                return False
            if cantype() and hdr() != "THE SCENE":
                yield 1.0
                if said == 0:
                    typed("OpenAI keeps dodging every question. Very human of you.")
                    yield 1.0
                    shot("s%d_freetalk_typed" % n)
                    yield from shots_done()
                    call(S["stage"], "SubmitInput")
                else:
                    log("pass at: %s | %s" % (hdr(), turn()))
                    submit("")
                said += 1
                yield from until(lambda: not cantype(), 10)
            yield 0.0
        yield 1.5
        shot("s%d_ballot_open" % n)
        yield from shots_done()
        submit("#vote 0")
        yield 1.5
        shot("s%d_ballot_picked" % n)
        yield from shots_done()
        submit("It sweated through the whole scene.")
        yield 1.0
        shot("s%d_vote_sent" % n)
        yield from shots_done()
        t0 = time.time()
        k = 0
        while not result():
            if endscreen():
                return False
            if time.time() - t0 > 200:
                log("no result line after 200 s")
                break
            if time.time() - t0 > 3.0 * (k + 1) and k < 8:
                k += 1
                shot("s%d_votes_%d" % (n, k))
            yield 0.0
        log("RESULT: %s | hdr=%s banner=%s" % (result(), hdr(), banner()))
        for i, d in enumerate((0.2, 0.6, 1.0, 1.5, 2.5)):
            yield d
            shot("s%d_result_%d" % (n, i))
            yield from shots_done()
        t0 = time.time()
        mine = False
        while True:
            h = hdr()
            if endscreen():
                return False
            if h not in ("THE CUT", "REACTIONS", "LAST WORD"):
                log("left the cut: hdr=%s" % h)
                break
            if time.time() - t0 > 300:
                break
            if h == "REACTIONS" and cantype() and not mine:
                mine = True
                yield 1.0
                shot("s%d_reaction_my_move" % n)
                yield from shots_done()
                submit("")
                yield from until(lambda: not cantype(), 10)
            yield 0.0
        return True

    def script():
        ok = yield from until(find, 60)
        if not ok:
            log("no show found")
            return
        unreal.SystemLibrary.execute_console_command(world(), "DisableAllScreenMessages")
        log("found show=%s stage=%s props=%d" % (S["show"].get_name(), S["stage"].get_name(), len(S["props"])))
        ok = yield from until(lambda: len(uws("WBP_Title_C")) > 0, 60)
        yield 4.0
        shot("title")
        yield from shots_done()
        yield 2.0
        shot("title_b")
        yield from shots_done()
        t = uws("WBP_Title_C")[0]
        t.get_editor_property("FreeButton").get_editor_property("on_clicked").broadcast()
        log("clicked Test for Free")
        S["mon"] = True
        yield 0.5
        shot("after_free")
        yield from shots_done()
        n = 1
        while n < 8:
            ok = yield from scene(n)
            if not ok:
                break
            n += 1
        # The reveal: the cast's last reactions, then See the results (WBP_Stage.ContinueButton).
        ok = yield from until(lambda: endscreen() or (hdr() == "THE REVEAL" and W("ContinueButton").is_visible()), 400)
        if not endscreen():
            yield 3.0
            shot("reveal")
            yield from shots_done()
            W("ContinueButton").get_editor_property("on_clicked").broadcast()
            log("clicked See the results")
        ok = yield from until(endscreen, 60)
        log("end screen=%s" % ok)
        for i in range(8):
            yield 2.5
            shot("end_%d" % i)
            yield from shots_done()
        log("DONE")

    S["co"] = script()

    def tick(dt):
        try:
            if S.get("mon"):
                monitor()
            pump_shots()
            if time.time() < S["wake"]:
                return
            try:
                r = next(S["co"])
            except StopIteration:
                if S["cur"] is None and not S["shots"]:
                    log("STOP finished")
                    unreal.unregister_slate_post_tick_callback(unreal._t113_handle)
                    unreal._t113_handle = None
                else:
                    S["co"] = iter(())
                return
            S["wake"] = time.time() + float(r or 0.0)
        except Exception as e:
            S["err"] += 1
            if S["err"] <= 30:
                log("ERR %s: %s" % (type(e).__name__, e))
            if S["err"] > 300:
                unreal.unregister_slate_post_tick_callback(unreal._t113_handle)
                unreal._t113_handle = None
                log("STOP too many errors")

    unreal._t113_handle = unreal.register_slate_post_tick_callback(tick)
    log("registered")
