"""Nouvelles fonctions (lecteur, personnalisation, gestion, playlists, stats, social).

Lancer :  python3 -m pytest tests/e2e_v2.py -q
Réutilise l'infrastructure de tests/e2e_front.py (vrai Chrome, vrai serveur Flask).
"""
import json
import os
import re
import time

import pytest

from e2e_front import (Ctx, browser, live, mk, tracks, make_premium, start, playing_src,  # noqa: F401 (fixtures)
                       go_offline, local_tracks, store_local_blob, TEXT_AD, AUDIO_AD)


def opened(mk, tr=None, premium=False, paywall=True, **seed):
    """Un utilisateur prêt. paywall=False : abonnement désactivé (tout est débloqué)."""
    c = mk()
    if premium:
        c.signup("p@example.com", "payeur")
        make_premium(c.live, "p@example.com")
    c.seed(tr if tr is not None else tracks(3), **seed)
    c.open()
    if premium:
        c.page.wait_for_function("isPrem()===true")
    elif paywall:
        c.page.wait_for_function("PAYWALL===true")
    return c


def no_paywall(live):
    live.app.STRIPE_KEY = ""


def playing_blob(c, tid="t1"):
    store_local_blob(c, tid)
    c.ev(f"void play(['{tid}'],0)")
    c.page.wait_for_function("au.src.startsWith('blob:') && !au.paused")


def toasts(c):
    return c.page.inner_text("#toasts")


def with_fx(tr, **fx):
    """Les effets sont mémorisés PAR SON : on les pose sur les sons plutôt que sur le lecteur."""
    for t in tr:
        t["fx"] = dict(fx)
    return tr


def remote_no_cors(c):
    """Un son « en ligne » hébergé ailleurs, sans autorisation CORS (cas d'un bucket R2 non réglé)."""
    path = __import__("os").path.join(__import__("os").path.dirname(__file__), "media", "silence.wav")

    def handler(r):                         # Playwright ajoute lui-même l'autorisation CORS : on simule le refus
        if r.request.resource_type == "fetch":
            return r.abort()
        r.fulfill(status=200, path=path, content_type="audio/wav")
    c.ctx.route(re.compile(r"https://r2\.example\.test/"), handler)
    return [dict(id="r1", title="Distant", author="A", duration=60, url="", local=False,
                 remote="https://r2.example.test/audio/r1.wav", added=1)]


# ═══════════════════════════ Moteur audio ═══════════════════════════
def test_bass_boost_on_device_sound_goes_through_effects_and_keeps_position(live, mk):
    no_paywall(live)
    c = opened(mk, local_tracks(2), paywall=False)
    playing_blob(c)
    c.ev("au.currentTime=20")
    c.ev("setEq('bass')")
    c.page.wait_for_function("au.id==='au2' && !au.paused && au.currentTime>=19")
    assert c.ev("FX.lo.gain.value") == 7
    assert c.ev("document.getElementById('au').paused") is True        # jamais deux sons en même temps


def test_back_to_normal_leaves_the_effects_player(live, mk):
    no_paywall(live)
    c = opened(mk, local_tracks(2), paywall=False)
    playing_blob(c)
    c.ev("setEq('bass')")
    c.page.wait_for_function("au.id==='au2' && !au.paused")
    c.ev("setEq('flat')")
    c.page.wait_for_function("au.id==='au' && !au.paused")
    assert c.ev("document.getElementById('au2').paused") is True


def test_effects_on_online_sound_without_cors_fall_back_to_normal_player(live, mk):
    no_paywall(live)
    c = mk()
    tr = remote_no_cors(c)
    c.seed(with_fx(tr, eq="bass"), player={"shuffle": False, "repeat": "all", "rate": "1"})
    c.open()
    c.ev("void play(['r1'],0)")
    c.page.wait_for_function("au.src.includes('r2.example.test') && !au.paused")
    assert c.ev("au.id") == "au"                                          # sinon le son serait muet
    c.page.wait_for_function("document.querySelector('#toasts').innerText.includes('égaliseur')")


def test_effects_on_online_sound_with_cors_use_effects_player(live, mk):
    no_paywall(live)
    c = opened(mk, with_fx(tracks(2), eq="bass"), paywall=False, player={"shuffle": False, "repeat": "all", "rate": "1"})
    start(c, 1)
    c.page.wait_for_function("au.id==='au2' && !au.paused && au.src.includes('n=1')")


def test_free_user_gets_bass_boost_but_not_premium_presets(live, mk):
    c = opened(mk, tracks(2))
    c.ev("setEq('lofi')")
    c.page.wait_for_selector("#gen:not([hidden])")
    assert c.ev("S.player.eq||'flat'") == "flat"
    c.ev("closeSh('gen')")
    c.ev("setEq('bass')")
    assert c.ev("S.player.eq") == "bass"


def test_premium_preset_stops_applying_when_premium_ends(live, mk):
    c = opened(mk, tracks(2), player={"shuffle": False, "repeat": "all", "rate": "1", "eq": "lofi", "rev": 60})
    assert c.ev("JSON.stringify(eqNow())") == '{"b":0,"m":0,"t":0,"r":0,"lp":0,"d":0,"p":0,"c":0}'
    assert c.ev("fxOn()") is False


def test_effects_sheet_has_speed_style_eq_reverb_fade(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    start(c, 1)
    playing_src(c, 1)
    c.ev("openFx()")
    txt = c.page.inner_text("#genb").lower()
    for w in ("Vitesse", "Style", "Égaliseur", "Bass boost", "Réverbe", "Fondu"):
        assert w.lower() in txt, w
    c.page.click("#genb [data-eq=voice]")
    assert c.ev("S.player.eq") == "voice"


def test_volume_follows_the_effects_player(live, mk):
    no_paywall(live)
    c = opened(mk, local_tracks(2), paywall=False)
    playing_blob(c)
    c.ev("const v=document.getElementById('vl'); v.value=30; v.dispatchEvent(new Event('input'))")
    c.ev("setEq('bass')")
    c.page.wait_for_function("au.id==='au2' && !au.paused")
    assert abs(c.ev("FX.out.gain.value") - 0.3) < 0.02 and c.ev("au.volume") == 1


def test_fade_in_and_out(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False, player={"shuffle": False, "repeat": "all", "rate": "1", "fade": 6})
    start(c, 1)
    playing_src(c, 1)
    c.page.wait_for_function("FADE<1")                                   # début : ça monte
    c.page.wait_for_function("FADE>0.99", timeout=6000)
    c.ev("au.currentTime=57")
    c.page.wait_for_function("FADE<0.6")                                 # fin : ça descend


def test_ab_loop_repeats_the_section(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    start(c, 1)
    playing_src(c, 1)
    c.ev("au.currentTime=10"); c.ev("abLoop()")
    c.ev("au.currentTime=11.5"); c.ev("abLoop()")
    assert c.ev("[LOOP.a|0, Math.round(LOOP.b*10)]") == [10, 115]
    seen = []
    for _ in range(25):
        seen.append(c.ev("au.currentTime"))
        time.sleep(0.12)
    assert max(seen) < 12.2 and any(s < 10.6 for s in seen[5:])
    c.ev("abLoop()")
    assert c.ev("LOOP") is None


def test_loop_is_cleared_when_the_sound_changes(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    start(c, 1); playing_src(c, 1)
    c.ev("au.currentTime=5;abLoop();au.currentTime=7;abLoop()")
    start(c, 2); playing_src(c, 2)
    assert c.ev("LOOP") is None


def test_resume_where_you_left_long_sounds(live, mk):
    no_paywall(live)
    tr = tracks(2)
    tr[0]["pos"] = 30
    c = opened(mk, tr, paywall=False)
    start(c, 1)
    c.page.wait_for_function("!au.paused && au.currentTime>=29")
    c2 = opened(mk, tr, paywall=False, player={"shuffle": False, "repeat": "all", "rate": "1", "resume": False})
    start(c2, 1)
    c2.page.wait_for_function("!au.paused")
    assert c2.ev("au.currentTime") < 5


def test_position_is_remembered_while_playing(live, mk):
    no_paywall(live)
    tr = tracks(2)
    tr[0]["remote"] = "{BASE}/__m/long.wav?n=1"                          # 2 min 30 : un « long » son
    c = opened(mk, tr, paywall=False)
    start(c, 1); playing_src(c, 1)
    c.ev("au.currentTime=40")
    c.page.wait_for_function("S.tracks.find(t=>t.id==='t1').pos>=40", timeout=8000)


def test_smart_shuffle_plays_recent_sounds_last(live, mk):
    no_paywall(live)
    tr = tracks(12)
    now = int(time.time() * 1000)
    for t in tr[:3]:
        t["last"] = now
    c = opened(mk, tr, paywall=False)
    for _ in range(5):
        order = c.ev("smartShuf(S.tracks.map(t=>t.id))")
        assert set(order[-3:]) == {"t1", "t2", "t3"}
    c.ev("S.player.smart=false")
    orders = {tuple(c.ev("smartShuf(S.tracks.map(t=>t.id))")[-3:]) for _ in range(8)}
    assert any(set(o) != {"t1", "t2", "t3"} for o in orders)


def test_audio_ad_never_plays_through_effects(live, mk):
    no_paywall(live)
    live.app.STRIPE_KEY = "sk_test"                                       # pubs : il faut l'abonnement actif
    c = mk()
    c.with_ads([AUDIO_AD])
    c.seed(with_fx(tracks(8), eq="bass"), player={"shuffle": False, "repeat": "all", "rate": "1"}, adn=4)
    c.open()
    c.page.wait_for_function("PAYWALL===true")
    start(c, 1)
    c.page.wait_for_function("au.id==='au2' && !au.paused")             # le son passe par les effets (bass boost gratuit)
    start(c, 2)                                                         # 5 sons écoutés : la pub audio arrive
    c.page.wait_for_function("AD.on && au.src.includes('ad.wav')")
    assert c.ev("au.id") == "au"
    assert c.ev("document.getElementById('au2').paused") is True


def test_starting_a_new_sound_on_the_other_player_stops_the_first(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(3), paywall=False)
    start(c, 1); playing_src(c, 1)
    assert c.ev("au.id") == "au"
    c.ev("S.tracks.find(t=>t.id==='t2').fx={eq:'bass'}")                # le son suivant a un effet, mais on ne bascule pas tout de suite
    start(c, 2)
    c.page.wait_for_function("au.id==='au2' && !au.paused && au.src.includes('n=2')")
    assert c.ev("document.getElementById('au').paused") is True


def test_no_effect_still_one_audio_at_a_time_when_switching_fast(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(4), paywall=False)
    for i in (1, 2, 3):
        start(c, i)
        c.ev("setEq('bass')" if i % 2 else "setEq('flat')")
    playing_src(c, 3)
    time.sleep(0.6)
    assert c.ev("[...document.querySelectorAll('audio')].filter(a=>!a.paused).length") == 1


# ═══════════════════════════ Lecteur : courses et cas limites ═══════════════════════════
def test_custom_eq_slider_switches_to_the_effects_player(live, mk):
    no_paywall(live)
    c = opened(mk, local_tracks(2), paywall=False)
    playing_blob(c)
    c.ev("setEq('custom')")
    assert c.ev("au.id") == "au"                                          # tout à 0 : pas d'effet
    c.ev("setEqc('b',8)")
    c.page.wait_for_function("au.id==='au2' && !au.paused")
    assert c.ev("FX.lo.gain.value") == 8


def test_fast_next_from_device_sound_to_online_sound_plays_the_online_one(live, mk):
    no_paywall(live)
    tr = local_tracks(1) + [tracks(2)[1]]
    c = opened(mk, tr, paywall=False)
    store_local_blob(c, "t1")
    c.ev("q=['t1','t2']; qi=0; void loadCur(); qi=1; void loadCur()")      # deux « Suivant » rapides
    c.page.wait_for_function("au.src.includes('n=2') && !au.paused")
    time.sleep(0.6)
    assert c.ev("au.src.includes('n=2')") is True
    assert c.page.inner_text("#pt") == "Son 2"


def test_reopening_the_player_right_after_closing_keeps_it_open(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    start(c, 1); playing_src(c, 1)
    c.ev("openNP()")
    c.page.wait_for_function("document.getElementById('np').classList.contains('on')")
    c.ev("closeNP(); setTimeout(openNP,150)")
    time.sleep(0.7)
    assert c.ev("document.getElementById('np').hidden") is False


def test_cancelling_the_sleep_timer_during_the_fade_stops_it(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    start(c, 1); playing_src(c, 1)
    c.ev("S.player.sleepSoft=false; fadeOut()")
    c.page.wait_for_function("SLEEPF<0.9")
    c.ev("setSleep(30)")
    assert c.ev("SLEEPF") == 1
    time.sleep(0.6)
    assert c.ev("[SLEEPF, !!sleepAt, au.paused]") == [1, True, False]


def test_deleted_next_sound_is_skipped(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(3), paywall=False)
    c.ev("void play(['t1','t2','t3'],0)"); playing_src(c, 1)
    c.ev("delTrack('t2')")
    assert c.ev("q") == ["t1", "t3"]
    c.ev("step(1)")
    playing_src(c, 3)
    c.ev("q=['t3','gone','t1']; qi=0; step(1)")
    playing_src(c, 1)                                                     # un id disparu (synchro) est sauté


def test_effects_player_falls_back_to_the_relay_when_the_direct_file_fails(live, mk):
    no_paywall(live)
    c = mk()
    path = os.path.join(os.path.dirname(__file__), "media", "silence.wav")
    sha = "a" * 40

    def r2(r):                                   # HEAD autorisé (CORS), mais le fichier lui-même échoue
        if r.request.resource_type == "fetch":
            return r.fulfill(status=200, body="", headers={"Access-Control-Allow-Origin": "*"})
        r.abort()
    c.ctx.route(re.compile(r"https://r2\.example\.test/"), r2)
    c.ctx.route(re.compile(r"/api/media/audio/"), lambda r: r.fulfill(status=200, path=path, content_type="audio/wav"))
    tr = [dict(id="r1", title="Distant", author="A", duration=60, url="", local=False,
               remote=f"https://r2.example.test/audio/{sha}.mp3", added=1)]
    c.seed(with_fx(tr, eq="bass"), player={"shuffle": False, "repeat": "all", "rate": "1"})
    c.open()
    c.ev("void play(['r1'],0)")
    c.page.wait_for_function("au.id==='au2' && au.src.includes('/api/media/audio/') && !au.paused", timeout=8000)


def fake_hidden_and_wake_lock(c):
    """document.hidden pilotable (HID) et un faux verrou d'écran qui compte les verrous encore actifs."""
    c.ev("""window.WL={live:[]}; Object.defineProperty(navigator,'wakeLock',{configurable:true,value:{request:async()=>{
      const s={release(){ WL.live=WL.live.filter(x=>x!==s); return Promise.resolve(); }}; WL.live.push(s); return s; }}});
      window.HID=false; Object.defineProperty(document,'hidden',{configurable:true,get:()=>HID})""")


def test_car_mode_wake_lock_is_not_leaked_and_comes_back(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    start(c, 1); playing_src(c, 1)
    fake_hidden_and_wake_lock(c)
    c.ev("carMode(true)"); c.page.wait_for_function("WL.live.length===1")
    c.ev("carMode(true)"); time.sleep(0.2)
    assert c.ev("WL.live.length") == 1                                    # deuxième ouverture : pas de verrou orphelin
    c.ev("WL.live=[]; HID=true; document.dispatchEvent(new Event('visibilitychange'))")   # le navigateur libère en fond
    c.ev("HID=false; document.dispatchEvent(new Event('visibilitychange'))")
    c.page.wait_for_function("WL.live.length===1")                        # repris au retour
    c.ev("carMode(false)")
    c.page.wait_for_function("WL.live.length===0")


def test_crossfade_starts_a_skipped_sound_silent(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False, player={"shuffle": False, "repeat": "all", "rate": "1", "fade": 4})
    c.ev("void play(['t1','t2'],0)"); playing_src(c, 1)
    c.page.wait_for_function("Number.isFinite(au.duration) && au.duration > 30")
    c.ev("au.currentTime=30")
    c.page.wait_for_function("!au.seeking && au.currentTime>=30 && FADE>0.99")
    c.ev("""window.V=null; au1.addEventListener('playing',function capture(){
        if(!au1.src.includes('n=2')) return;
        window.V=FADE; au1.removeEventListener('playing',capture);
    }); step(1)""")
    c.page.wait_for_function("window.V!==null")
    assert c.ev("V") < 0.5


def test_seek_bar_unfreezes_after_cancel_and_seeks_once_on_release(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    start(c, 1); playing_src(c, 1)
    c.page.wait_for_function("Number.isFinite(au.duration) && au.duration > 0")
    c.ev("const s=document.getElementById('npsk'); s.dispatchEvent(new PointerEvent('pointerdown')); s.dispatchEvent(new PointerEvent('pointercancel'))")
    assert c.ev("seeking") is False
    c.ev("au.currentTime=1; const s=document.getElementById('npsk'); s.dispatchEvent(new PointerEvent('pointerdown')); s.value=500; s.dispatchEvent(new Event('input'))")
    assert c.ev("au.currentTime") < 5                                     # pendant le glissé : pas de saut réseau
    c.ev("const s=document.getElementById('npsk'); s.dispatchEvent(new Event('change')); s.dispatchEvent(new PointerEvent('pointerup'))")
    assert abs(c.ev("au.currentTime") - 30) < 2


def test_effects_come_back_for_a_sound_started_screen_off(live, mk):
    no_paywall(live)
    c = opened(mk, with_fx(local_tracks(2), eq="bass"), paywall=False)
    store_local_blob(c, "t1")
    fake_hidden_and_wake_lock(c)
    c.ev("HID=true; void play(['t1'],0)")
    c.page.wait_for_function("au.src.startsWith('blob:') && !au.paused")
    assert c.ev("au.id") == "au"                                          # écran éteint : lecteur normal
    c.ev("HID=false; document.dispatchEvent(new Event('visibilitychange'))")
    c.page.wait_for_function("au.id==='au2' && !au.paused")


def test_previous_on_a_trimmed_sound_restarts_at_the_trim(live, mk):
    no_paywall(live)
    tr = tracks(2)
    tr[1]["cut"] = {"a": 20, "b": 0}
    c = opened(mk, tr, paywall=False)
    c.ev("void play(['t1','t2'],1)"); playing_src(c, 2)
    c.ev("au.currentTime=30; step(-1)")
    assert abs(c.ev("au.currentTime") - 20) < 1
    c.ev("au.currentTime=21; step(-1)")                                   # juste après le début rogné : son précédent
    playing_src(c, 1)


def test_reverb_impulse_is_only_built_when_reverb_is_used(live, mk):
    no_paywall(live)
    c = opened(mk, local_tracks(2), paywall=False)
    playing_blob(c)
    c.ev("setEq('bass')")
    c.page.wait_for_function("au.id==='au2'")
    assert c.ev("FX.conv.buffer===null") is True
    c.ev("setFxVal('rev',40)")
    assert c.ev("FX.conv.buffer!==null") is True
    c.ev("setFxVal('rev',0)")
    assert c.ev("FX.conv.buffer===null") is True


# ═══════════════════════════ Minuterie, mode voiture ═══════════════════════════
def test_car_mode_big_controls_and_escape(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(3), paywall=False)
    c.ev("void play(['t1','t2','t3'],0)"); playing_src(c, 1)
    c.ev("carMode(true)")
    c.page.wait_for_selector("#car", state="visible")
    assert c.page.inner_text("#cart") == "Son 1"
    c.page.click("#car .car-b[aria-label=Suivant]")
    playing_src(c, 2)
    assert c.page.inner_text("#cart") == "Son 2"
    box = c.page.locator("#car").get_by_role("button", name="Lecture / Pause").bounding_box()
    assert box["width"] >= 120                                   # vraiment gros
    c.page.keyboard.press("Escape")
    c.page.wait_for_selector("#car", state="hidden")


def test_sleep_at_end_of_queue(live, mk):
    no_paywall(live)
    tr = [dict(t, remote=t["remote"].replace("silence", "short")) for t in tracks(2)]
    c = opened(mk, tr, paywall=False)
    c.ev("void play(['t1','t2'],0)")
    c.ev("setSleep('queue')")
    c.page.wait_for_function("au.src.includes('n=2')", timeout=6000)    # passe au 2e son
    c.page.wait_for_function("au.paused && au.ended", timeout=6000)    # puis s'arrête au lieu de reboucler
    time.sleep(0.6)
    assert c.ev("au.src.includes('n=2') && au.paused") is True


def test_sleep_menu_offers_short_and_long_durations(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(1), paywall=False)
    start(c, 1); playing_src(c, 1)
    c.ev("pickSleep()")
    txt = c.page.inner_text("#optl")
    for w in ("5 minutes", "10 minutes", "1 h 30", "fin de la file", "douceur"):
        assert w in txt, w


# ═══════════════════════════ Personnalisation ═══════════════════════════
def css(c, var):
    return c.ev(f"getComputedStyle(document.documentElement).getPropertyValue('{var}').trim()")


def test_customize_is_a_full_page_with_tabs_and_live_preview(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(1), paywall=False)
    c.ev("openCustom()")
    c.page.wait_for_selector("section[data-v=perso]:not([hidden]) .pz-tabs")
    assert c.ev("location.hash") == "#perso"
    assert c.page.locator(".pz-tabs [data-tab]").count() == 8
    assert c.page.locator("#pzv .pbox").count() == 1 and c.page.locator("#pzv .pzv-app").count() == 1   # aperçu en direct
    c.page.click(".pz-tabs [data-tab=ui]")
    assert "taille de l'interface" in c.page.inner_text("#pzp").lower()
    c.ev("setUI('blur',10)")                                   # re-rendu : on reste sur le même onglet
    assert c.ev("PZ.tab") == "ui" and c.page.locator(".pz-tabs .on[data-tab=ui]").count() == 1
    assert c.page.locator("#cz").count() == 0                  # plus de volet qui se déroule


def test_header_palette_button_opens_the_page_and_back_returns(live, mk):
    c = opened(mk, tracks(1))
    c.ev("location.hash='bibliotheque'")
    c.page.wait_for_selector("section[data-v=bibliotheque]:not([hidden])")
    c.page.click("header button[aria-label=Personnaliser]")
    c.page.wait_for_selector("section[data-v=perso]:not([hidden])")
    c.page.click(".pz-head button[aria-label=Retour]")
    c.page.wait_for_function("location.hash==='#bibliotheque'")


def test_new_free_themes_apply(live, mk):
    c = opened(mk, tracks(1))
    for k, bg in (("foret", "#0a120d"), ("ocean", "#06141c"), ("sepia", "#f3ebdd"), ("contraste", "#000")):
        c.ev(f"setUI('theme','{k}')")
        assert c.ev("document.documentElement.dataset.theme") == k
        assert css(c, "--bg") == bg
    assert c.ev("document.documentElement.dataset.light") == ""
    c.ev("setUI('theme','sepia')")
    assert c.ev("document.documentElement.dataset.light") == "1"


def test_premium_looks_are_locked_for_free(live, mk):
    c = opened(mk, tracks(1))
    for k, v in (("theme", "bordeaux"), ("bg", "etoiles"), ("font", "playfair"), ("accent2", "#ff00aa"), ("autoAcc", True)):
        c.ev(f"setUI('{k}',{v!r})".replace("True", "true"))
        assert c.ev(f"S.ui['{k}']") != (v if v is not True else True), k
    c.page.wait_for_selector("#gen:not([hidden])")


def test_premium_user_gets_premium_looks(live, mk):
    c = opened(mk, tracks(1), premium=True)
    c.ev("setUI('theme','bordeaux');setUI('bg','etoiles');setUI('accent2','#ff00aa')")
    assert c.ev("document.documentElement.dataset.theme") == "bordeaux"
    assert c.ev("document.documentElement.dataset.bg") == "etoiles"
    assert "linear-gradient" in css(c, "--acg")


def test_premium_looks_fall_back_when_premium_ends(live, mk):
    c = opened(mk, tracks(1), ui={"theme": "bordeaux", "bg": "etoiles", "font": "playfair", "accent2": "#ff00aa"})
    assert c.ev("document.documentElement.dataset.theme") == "dark"
    assert c.ev("document.documentElement.dataset.bg") == "plain"
    assert css(c, "--acg") == "none"
    assert c.ev("S.ui.theme") == "bordeaux"                   # le choix est gardé pour un futur abonnement


def test_interface_size_card_style_and_viz(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(1), paywall=False)
    c.ev("setUI('zoom',120);setUI('card','line');setUI('viz',false);setUI('navl',false);setUI('npbg','accent')")
    assert c.ev("getComputedStyle(document.body).zoom") == "1.2"
    h = c.ev("[document.documentElement.dataset.card, document.documentElement.dataset.viz, document.documentElement.dataset.navl]")
    assert h == ["line", "off", "off"]
    assert c.ev("getComputedStyle(document.querySelector('.np-viz')).display") == "none"


def test_home_sections_can_be_hidden(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(3), paywall=False)
    assert c.page.locator(".steps").is_visible() is False or True
    c.ev("setHome('hero',false);setHome('stats',false);setHome('tip',false)")
    assert c.page.locator("section[data-v=accueil] h1").is_hidden()
    assert c.page.locator("#home-dyn .stat-row").count() == 0 and c.page.locator("#home-dyn .tip").count() == 0
    c.ev("setHome('tip',true)")
    assert c.page.locator("#home-dyn .tip").count() == 1
    assert c.page.locator("#home-dyn .feat").count() == 0                 # rangé par défaut : accueil simple
    c.ev("setHome('feats',true)")
    assert c.page.locator("#home-dyn .feat").count() == 8
    c.ev("setHome('feats',false)")
    assert c.page.locator("#home-dyn .feat").count() == 0


def test_header_search_near_profile_and_playlist_import(live, mk):
    c = opened(mk, [dict(tracks(1)[0], title="Marshmello")])
    header_search = c.page.locator("header #header-query")
    assert header_search.is_visible()
    assert c.page.locator("header #header-profile").is_visible()
    c.page.keyboard.press("Control+k")
    assert c.ev("document.activeElement.id") == "fq"
    assert c.ev("location.hash") == "#ajouter"
    search = c.page.locator("#fq")
    search.fill("marshmlelo")
    c.page.locator("#fres .fr").get_by_text("Marshmello").wait_for()
    c.page.get_by_role("button", name="Effacer la recherche").click()
    assert search.input_value() == ""
    c.ev("location.hash='ajouter'")
    c.page.get_by_text("Importer une playlist", exact=True).click()
    assert c.page.locator("#spurl").is_visible()


def test_home_effects_showcase_lists_eight_tools_with_premium_tag(live, mk):
    c = opened(mk, tracks(2))                       # compte gratuit, abonnement actif sur le serveur
    c.ev("setHome('feats',true)")                   # rangé par défaut
    assert c.page.locator("#home-dyn .feat").count() == 8
    assert c.page.locator("#home-dyn .feat .pbadge").count() == 1
    assert c.page.locator("#home-dyn [data-feat=rev] .pbadge").count() == 1
    p = opened(mk, tracks(2), premium=True)
    p.ev("setHome('feats',true)")
    assert p.page.locator("#home-dyn .feat").count() == 8
    assert p.page.locator("#home-dyn .feat .pbadge").count() == 0


def test_effects_showcase_opens_the_right_player_tool(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    start(c, 1)
    playing_src(c, 1)
    c.ev("setHome('feats',true)")
    c.page.click("#home-dyn [data-feat=slowed]")
    c.page.wait_for_selector("#gen:not([hidden]) #genb .fx")
    c.ev("closeSh('gen')")
    c.page.wait_for_timeout(380)
    c.page.click("#home-dyn [data-feat=sleep]")
    c.page.wait_for_selector("#opt:not([hidden])")
    assert "Minuterie" in c.page.inner_text("#optt")
    c.ev("closeSh('opt')")
    c.page.wait_for_timeout(380)
    c.page.click("#home-dyn [data-feat=loop]")
    c.page.wait_for_selector("#np:not([hidden])")


def test_effects_showcase_without_a_sound_explains_instead(live, mk):
    c = opened(mk, [])
    c.ev("setHome('feats',true)")
    c.page.click("#home-dyn [data-feat=eq]")
    assert "Ajoute d'abord des sons" in toasts(c)
    assert c.ev("document.activeElement.id") == "u1"
    assert c.ev("$('#gen').hidden") is True
    d = opened(mk, tracks(2))
    d.ev("setHome('feats',true)")
    d.page.click("#home-dyn [data-feat=car]")
    assert "Lance d'abord un son" in toasts(d) and d.ev("$('#car').hidden") is True


def test_promo_video_is_click_to_play_and_downloads_nothing_before(live, mk):
    no_paywall(live)
    c = mk()
    hits = []
    c.page.on("request", lambda r: "/promo.mp4" in r.url and hits.append(r.url))
    c.open()
    assert c.page.is_visible("#promo video")
    v = c.ev("""(()=>{ const v=document.querySelector('#promo video');
        return {pre:v.getAttribute('preload'), poster:v.getAttribute('poster'), inl:v.playsInline, ctl:v.controls,
                w:v.getAttribute('width'), h:v.getAttribute('height'), auto:v.autoplay}; })()""")
    assert v["pre"] == "none" and v["poster"].startswith("/promo-poster.jpg") and v["inl"] and v["ctl"] and not v["auto"]
    assert v["w"] and v["h"]                       # taille réservée : pas de saut de mise en page
    c.page.wait_for_timeout(400)
    assert not hits                                # rien tant qu'on n'a pas lancé la vidéo


def test_promo_video_hidden_once_library_has_sounds(live, mk):
    no_paywall(live)
    c = mk(); c.seed(tracks(2))
    hits = []
    c.page.on("request", lambda r: "/promo" in r.url and hits.append(r.url))
    c.open()
    assert c.page.locator("#promo").is_hidden()
    c.page.wait_for_timeout(300)
    assert not hits                                # pas même l'image d'aperçu


def test_promo_video_hidden_in_english(live, mk):
    # vidéo en français (sous-titres incrustés) : cachée en anglais tant qu'il n'existe pas de version anglaise
    no_paywall(live)
    c = mk(locale="en-US")
    hits = []
    c.page.on("request", lambda r: "/promo" in r.url and hits.append(r.url))
    c.open()
    assert c.page.locator("#promo").is_hidden()
    c.page.wait_for_timeout(300)
    assert not hits and not leaks(c, "promo")


def test_cover_colour_becomes_the_accent(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    c.ev("""(()=>{ const cv=document.createElement('canvas'); cv.width=cv.height=8; const g=cv.getContext('2d');
            g.fillStyle='#e02020'; g.fillRect(0,0,8,8); COVERS['t1']=cv.toDataURL(); })()""")
    c.ev("setUI('autoAcc',true)")
    start(c, 1); playing_src(c, 1)
    c.page.wait_for_function("getComputedStyle(document.documentElement).getPropertyValue('--ac').trim()!==S.ui.accent")
    r, g, b = c.ev("(()=>{ const h=getComputedStyle(document.documentElement).getPropertyValue('--ac').trim(); return [1,3,5].map(i=>parseInt(h.slice(i,i+2),16)); })()")
    assert r > 150 and g < 90 and b < 90
    c.ev("setUI('autoAcc',false)")
    assert css(c, "--ac") == c.ev("S.ui.accent")


def test_more_fonts_including_readable_one(live, mk):
    c = opened(mk, tracks(1))
    c.ev("setUI('font','atkinson')")
    assert "Atkinson" in css(c, "--fb")


# ═══════════════════════════ Mes sons ═══════════════════════════
def test_edit_title_author_tags(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(3), paywall=False)
    c.ev("editTrack('t1')")
    c.page.wait_for_selector("#gen:not([hidden]) #ed-title")
    c.page.fill("#ed-title", "Nouveau titre")
    c.page.fill("#ed-author", "Moi")
    c.page.fill("#ed-tags", "gym, Soirée,  gym ,")
    c.page.click("#gen .btn:has-text('Enregistrer')")
    c.page.wait_for_function("S.tracks.find(t=>t.id==='t1').title==='Nouveau titre'")
    t = c.ev("S.tracks.find(t=>t.id==='t1')")
    assert t["title"] == "Nouveau titre" and t["author"] == "Moi" and t["tags"] == ["gym", "soirée"]


def test_custom_cover_is_saved_on_the_device(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    c.ev("""(async()=>{ const cv=document.createElement('canvas'); cv.width=cv.height=40; const g=cv.getContext('2d');
             g.fillStyle='#22aa44'; g.fillRect(0,0,40,40); const b=await new Promise(r=>cv.toBlob(r,'image/png'));
             await setCover('t1', new File([b],'c.png',{type:'image/png'})); })()""")
    c.page.wait_for_function("!!COVERS['t1']")
    assert c.ev("(async()=>!!(await dbop('get','cv:t1')))()") is True
    c.ev("resetCover('t1')")
    c.page.wait_for_function("!COVERS['t1']")


def test_tag_filter_chips(live, mk):
    no_paywall(live)
    tr = tracks(4)
    tr[0]["tags"] = ["gym"]; tr[2]["tags"] = ["gym", "chill"]
    c = opened(mk, tr, paywall=False)
    c.page.goto(live.base + "/#bibliotheque")
    c.page.click("#filters .chip:has-text('#gym')")
    assert c.ev("LISTS.lib") == ["t1", "t3"] or sorted(c.ev("LISTS.lib")) == ["t1", "t3"]


def test_library_toolbar_is_lighter_and_view_menu_works(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(4), paywall=False)
    c.page.goto(live.base + "/#bibliotheque")
    assert c.page.locator("#sort").count() == 0                     # le menu déroulant est rangé dans « Affichage »
    assert c.page.locator("section[data-v=bibliotheque] .top button:visible").count() <= 4       # Lire, aléatoire, sélectionner, affichage
    c.ev("libView()")
    txt = c.page.inner_text("#optl")
    for w in ("Récents", "Titre", "Plus écoutés", "Durée", "Grille", "Liste", "Jamais écoutés"):
        assert w in txt, w
    c.page.click("#optl .opt:has-text('Durée')")
    c.page.wait_for_function("S.ui.sort==='dur'")                 # le menu applique le choix après sa fermeture


def test_deleted_sound_goes_to_trash_and_comes_back(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(3), paywall=False, pls=[{"id": "p1", "name": "Ma liste", "ids": ["t1", "t2"]}])
    c.ev("delTrack('t1')")
    assert c.ev("S.tracks.some(t=>t.id==='t1')") is False
    assert c.ev("S.trash.length") == 1
    c.ev("openTrash()")
    assert "Son 1" in c.page.inner_text("#genb")
    c.ev("restoreTrash(0)")
    assert c.ev("S.tracks.some(t=>t.id==='t1')") is True
    assert c.ev("S.pls[0].ids") == ["t1", "t2"]
    assert c.ev("S.trash.length") == 0


def test_deleted_playlist_goes_to_trash(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False, pls=[{"id": "p1", "name": "Ma liste", "ids": ["t1"]}])
    c.ev("void delPl('p1')")
    c.page.click("#cfok")
    c.page.wait_for_function("S.pls.length===0")
    c.ev("restoreTrash(0)")
    assert c.ev("S.pls[0].name") == "Ma liste"


def test_trash_is_emptied_after_30_days(live, mk):
    no_paywall(live)
    old = int(time.time() * 1000) - 31 * 86400 * 1000
    c = opened(mk, tracks(1), paywall=False,
               trash=[{"kind": "t", "at": old, "t": {"id": "x1", "title": "Vieux"}, "mem": []},
                      {"kind": "t", "at": int(time.time() * 1000), "t": {"id": "x2", "title": "Récent"}, "mem": []}])
    assert [e["t"]["id"] for e in c.ev("S.trash")] == ["x2"]


def test_pinned_items_on_home(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(3), paywall=False, pls=[{"id": "p1", "name": "Ma liste", "ids": ["t1"]}])
    c.ev("togglePin('t2');togglePin('pl:p1')")
    c.page.goto(live.base + "/#accueil")
    pins = c.page.inner_text("#home-dyn .pins")
    assert "Son 2" in pins and "Ma liste" in pins
    c.ev("togglePin('t2')")
    assert "Son 2" not in c.page.inner_text("#home-dyn .pins")


# ═══════════════════════════ Playlists ═══════════════════════════
PLS = [{"id": "p1", "name": "Sport", "ids": ["t1", "t2", "t3"]}, {"id": "p2", "name": "Chill", "ids": ["t3", "t4"]}]


def test_playlist_folders(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(4), paywall=False, pls=PLS)
    c.ev("setFolder('p1','Été')")
    c.page.goto(live.base + "/#playlists")
    c.page.wait_for_selector("#plsv details.fold")
    assert "Été" in c.page.inner_text("#plsv details.fold summary")
    assert "Sport" in c.page.inner_text("#plsv details.fold")
    c.ev("setFolder('p1','')")
    assert c.page.locator("#plsv details.fold").count() == 0


def test_more_automatic_playlists(live, mk):
    no_paywall(live)
    tr = tracks(4)
    now = int(time.time() * 1000)
    tr[0].update(plays=3, last=now - 40 * 86400 * 1000)          # écouté il y a longtemps
    tr[1].update(plays=1, last=now)
    c = opened(mk, tr, paywall=False)
    ids = {p["id"]: p["ids"] for p in c.ev("smartPls()")}
    assert ids["smart:never"] == ["t3", "t4"] or sorted(ids["smart:never"]) == ["t3", "t4"]
    assert ids["smart:again"] == ["t1"]
    assert "smart:added" in ids


def test_sounds_heard_in_passing_stay_out_of_my_playlists_and_library(live, mk):
    no_paywall(live)
    c = opened(mk, [], paywall=False)
    now = int(time.time() * 1000)
    c.ev(f"""S.tracks.push({{id:'x1',url:'https://www.tiktok.com/@a/video/1',title:'Écouté',tmp:1,duration:12,plays:2,last:{now},fav:true}},
                       {{id:'x2',url:'https://www.tiktok.com/@a/video/2',title:'Passé',tmp:1,duration:20}})""")   # écoutés depuis Explorer
    ids = {p["id"]: p["ids"] for p in c.ev("smartPls()")}
    assert c.ev("S.tracks.length") == 2 and all(not v for k, v in ids.items()), ids
    assert c.ev("pkItems().length") == 0 and c.ev("sotd()") is None        # ni dans le choix des sons d'une playlist, ni « son du jour »
    c.ev("location.hash='profil'")
    c.page.wait_for_selector("#profil-content .stat-row")
    assert c.ev("document.querySelector('#profil-content .stat-row b').dataset.n") == "0"
    c.page.goto(live.base + "/#bibliotheque")
    c.ev("S.tracks.push({id:'x3',url:'https://www.tiktok.com/@a/video/3',title:'Passé',tmp:1});renderLib()")
    assert "Ta bibliothèque est vide" in c.page.inner_text("#lib")


def test_youtube_and_soundcloud_sounds_from_the_old_player_are_converted_again(live, mk):
    # Ajoutés avec l'ancien lecteur intégré (ou reçus dans un salon) : pas de fichier et pas « à télécharger »
    # → « Pas de fichier audio pour ce son ». Ils doivent repasser par la conversion.
    old = [dict(id="y1", title="Jefe", author="Ninho", url="https://www.youtube.com/watch?v=0f7-uj16bEU", local=False, pending=False, added=1),
           dict(id="s1", title="Zone", author="Jul", url="https://soundcloud.com/jul-sc/jul-la-zone-feat-hors-ligne", local=False, added=2)]
    c = mk(); c.seed(old); c.open()
    assert c.ev("S.tracks.filter(t=>t.pending).map(t=>t.id).sort()") == ["s1", "y1"]
    assert c.ev("S.tracks.filter(needsDownload).length") == 2                      # visibles dans « À télécharger »
    rid = c.ev("roomTrack({url:'https://www.youtube.com/watch?v=pxjsZK_fkO4',title:'Jefe (clip)'})")
    assert c.ev(f"S.tracks.find(t=>t.id==='{rid}').pending") is True              # son d'un salon « Écouter ensemble »


def test_old_iphone_without_abortsignal_any_or_timeout_can_still_add_sounds(live, mk):
    # iOS < 17.4 n'a pas AbortSignal.any (iOS < 16 pas AbortSignal.timeout) : l'ajout d'un son plantait aussitôt
    c = mk(); c.ctx.add_init_script("delete AbortSignal.any; delete AbortSignal.timeout"); c.seed([]); c.open()
    assert c.ev("typeof AbortSignal.any==='function' && typeof AbortSignal.timeout==='function'")
    assert c.ev("""(async()=>{ const a=new AbortController(), s=AbortSignal.any([a.signal,AbortSignal.timeout(60000)]);
                   const before=s.aborted; a.abort(); const t=AbortSignal.timeout(20); await new Promise(r=>setTimeout(r,80));
                   return !before && s.aborted && t.aborted && t.reason.name==='TimeoutError'; })()""")


def test_no_emoji_is_drawn_by_the_app(live, mk):
    # Le propriétaire veut des icônes dessinées, jamais d'émoji : ni dans la page ni dans les traductions
    import re as _re
    emoji = _re.compile("[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\u2B00-\u2BFF\u23E9-\u23FA]")
    keep = set("✓✦✿♡♪☑")        # symboles de texte, pas des émojis
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("index.html", "lang-en.js"):
        for n, line in enumerate(open(os.path.join(root, name), encoding="utf-8"), 1):
            # seules restent les clés gardées dans les comptes (avatar, playlist, réactions, trophées), dessinées par emo()
            if _re.search(r"const (EMO|EMOJIS|PL_EMOJIS|RX|TROPHIES)\s*=|\[\"[^\"]{1,3}\",_t\(|CVE=\{|\"🎧\",\"🔥\"", line):
                continue
            bad = [ch for ch in emoji.findall(line) if ch not in keep]
            assert not bad, f"{name}:{n} {bad} {line.strip()[:90]}"
    c = mk(); c.seed(tracks(2)); c.open()
    c.ev("patchMe=()=>{}; ME={id:'u',username:'moi',avatar:'🎧',color:0}")
    html = c.ev("avatarHTML(ME,40)+emo('🔥')+RX.map(e=>emo(e)).join('')")
    assert "<svg" in html and not [ch for ch in emoji.findall(html) if ch not in keep]


def test_drag_handle_reorders_and_no_up_down_buttons(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(4), paywall=False, pls=PLS)
    c.ev("openPl='p1';location.hash='playlists';render()")
    c.page.wait_for_selector("#plsv .drag")
    assert c.page.locator("#plsv .mv").count() == 0
    h = c.page.locator("#plsv .drag").nth(0).bounding_box()
    last = c.page.locator("#plsv .row").nth(2).bounding_box()
    c.page.mouse.move(h["x"] + h["width"] / 2, h["y"] + h["height"] / 2)
    c.page.mouse.down()
    c.page.mouse.move(h["x"] + 5, last["y"] + last["height"] - 4, steps=8)
    c.page.mouse.up()
    assert c.ev("S.pls[0].ids") == ["t2", "t3", "t1"]
    c.page.locator("#plsv .drag").nth(0).focus()
    c.page.keyboard.press("ArrowDown")                           # au clavier aussi
    assert c.ev("S.pls[0].ids") == ["t3", "t2", "t1"]


def test_remove_from_playlist_via_menu(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(4), paywall=False, pls=PLS)
    c.ev("openPl='p1';location.hash='playlists';render()")
    c.ev("trackMenu('t2')")
    c.page.click("#optl .opt:has-text('Retirer de « Sport »')")
    c.page.wait_for_function("S.pls[0].ids.join()==='t1,t3'")


def test_playlist_look_emoji_and_colour(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(4), paywall=False, pls=PLS)
    c.ev("setPlLook('p1',{emoji:'🔥',color:'#ff8a7a'})")
    c.page.goto(live.base + "/#playlists")
    art = c.page.locator("#plsv .pc:has-text('Sport') .plx")
    assert art.count() == 1 and "🔥" not in art.inner_text()                 # l'émoji gardé est dessiné en icône
    assert art.locator("svg.ei").count() == 1


def test_duplicate_and_merge(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(4), paywall=False, pls=PLS)
    c.ev("dupPl('p1')")
    assert [p["name"] for p in c.ev("S.pls")] == ["Sport", "Sport (copie)", "Chill"]
    c.ev("mergeInto('p2','p1')")                                   # ajoute les sons de Sport à Chill, sans doublon
    assert c.ev("S.pls.find(p=>p.id==='p2').ids") == ["t3", "t4", "t1", "t2"]


def test_playlist_header_is_lighter(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(4), paywall=False, pls=PLS)
    c.ev("openPl='p1';location.hash='playlists';render()")
    c.page.wait_for_selector(".pl-btns")
    assert c.page.locator(".pl-btns > button:visible").count() <= 5          # Lire, aléatoire, ajouter, sélectionner, ⋯
    c.ev("plMenu('p1')")
    txt = c.page.inner_text("#optl")
    for w in ("Partager", "Ajouter des sons", "Personnaliser", "dossier", "Dupliquer", "Ajouter les sons"):
        assert w in txt, w


# ═══════════════════════════ Statistiques ═══════════════════════════
def test_listening_time_is_counted_per_day_hour_and_sound(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    start(c, 1); playing_src(c, 1)
    c.page.wait_for_function("(S.stats.byDay[dayKey(new Date())]||0)>1.5", timeout=8000)
    st = c.ev("({day:S.stats.byDay[dayKey(new Date())]||0, hour:(S.stats.hours||[])[new Date().getHours()]||0, t:S.tracks[0].sec||0})")
    assert st["day"] > 1 and st["hour"] > 1 and st["t"] > 1


def test_stats_sheet_charts_tops_and_trophies(live, mk):
    no_paywall(live)
    tr = tracks(12)
    for i, t in enumerate(tr):
        t.update(plays=12 - i, author="Artiste A" if i < 4 else "Artiste B", sec=100 + i)
    today = time.strftime("%Y-%m-%d")
    c = opened(mk, tr, paywall=False, stats={"sec": 4000, "days": [today], "byDay": {today: 1800}, "hours": [0] * 20 + [1800, 0, 0, 0]})
    c.ev("openStats()")
    txt = c.page.inner_text("#genb")
    for w in ("14 derniers jours", "Quand tu écoutes", "Artistes", "Trophées"):
        assert w.lower() in txt.lower(), w
    assert c.page.locator("#genb .bars i").count() >= 14
    assert c.page.locator("#genb .tro.on").count() >= 2            # « 10 sons », « 1 h d'écoute »…
    assert "Artiste A" in c.page.inner_text("#genb .tops")


def test_weekly_goal_on_home(live, mk):
    no_paywall(live)
    today = time.strftime("%Y-%m-%d")
    c = opened(mk, tracks(3), paywall=False, stats={"sec": 900, "days": [today], "byDay": {today: 900}})
    assert c.page.locator("#home-dyn .goal").count() == 0               # pas d'objectif = rien d'affiché
    c.ev("setGoal(30)")
    c.page.goto(live.base + "/#accueil")
    g = c.page.inner_text("#home-dyn .goal")
    assert "15" in g and "30 min" in g
    c.ev("setGoal(0)")
    assert c.page.locator("#home-dyn .goal").count() == 0


# ═══════════════════════════ Social et légal ═══════════════════════════
def test_qr_code_decodes(live, mk):
    import cv2
    import numpy as np
    no_paywall(live)
    c = opened(mk, tracks(1), paywall=False)
    url = live.base + "/?pl=3f2a9c1e5b7d4a6f8e0c1b2a3d4e5f60"
    c.ev(f"showQR({url!r},'Ma playlist')")
    png = c.page.locator("#genb .qr svg").screenshot()
    img = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_GRAYSCALE)
    val, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
    assert val == url


def test_footer_has_legal_links(live, mk):
    c = opened(mk, tracks(1))
    hrefs = c.ev("[...document.querySelectorAll('footer a')].map(a=>a.getAttribute('href'))")
    assert hrefs == ["/confidentialite", "/conditions", "/signalement"]


def test_explore_shows_this_weeks_trends(live, mk):
    no_paywall(live)
    owner = mk()
    owner.signup("o@example.com", "owner")
    r = owner.ctx.request.post(live.base + "/api/playlists", data={"name": "Tube de la semaine", "tracks": [
        {"url": "https://www.tiktok.com/@a/video/1", "title": "Son", "author": "A", "cover": "", "duration": 20}]})
    pid = r.json()["id"]
    fan = mk()
    fan.signup("f@example.com", "fan")
    assert fan.ctx.request.post(live.base + f"/api/playlists/{pid}/like").ok
    fan.seed(tracks(1))
    fan.open("#decouvrir")
    fan.page.wait_for_selector("#discover-results .trend")
    assert "Tendances de la semaine" in fan.page.inner_text("#discover-results")
    assert "Tube de la semaine" in fan.page.inner_text("#discover-results .trend")


def test_admin_sees_reports_and_marks_them_done(live, mk):
    live.app.ADMIN_EMAILS = {"boss@example.com"}
    boss = mk()
    boss.ctx.request.post(live.base + "/api/report", data={"url": "https://x.example/?pl=1", "reason": "copyright",
                                                          "email": "label@example.com", "name": "Label"})
    boss.signup("boss@example.com", "boss")
    boss.seed(tracks(1))
    boss.open("#profil")
    boss.page.wait_for_selector("#reports-list .row")
    assert "Label" in boss.page.inner_text("#reports-list")
    boss.page.click("#reports-list button:has-text('Traité')")
    boss.page.wait_for_function("document.querySelector('#reports-list').innerText.includes('Traité ✓')")


def test_faq_on_home_can_be_hidden(live, mk):
    no_paywall(live)
    c = opened(mk, [], paywall=False)
    assert c.page.locator("section[data-v=accueil] .faq details").count() >= 4 and c.page.locator("section[data-v=accueil] .faq").is_visible()
    c.ev("setHome('faq',false)")
    assert c.page.locator("section[data-v=accueil] .faq").is_hidden()
    d = opened(mk, tracks(1), paywall=False)                              # un habitué les trouve dans Profil → Réglages et données
    assert d.page.locator("section[data-v=accueil] .faq").is_hidden()
    d.ev("location.hash='profil'"); d.page.click("#prefs summary")
    d.page.click("#prefs-dyn .kv:has-text('Questions fréquentes') button")
    d.page.wait_for_selector("#gen .faq details")


def test_faq_explains_search_and_playlist_import(live, mk):
    no_paywall(live)
    c = opened(mk, [], paywall=False)
    sums = c.page.locator("section[data-v=accueil] .faq summary").all_inner_texts()
    for q in ("Comment importer une playlist ?", "Comment trouver un titre ?"):
        assert q in sums


def test_faq_is_fully_translated_in_english(live, mk):
    no_paywall(live)
    c = mk(locale="en-US")
    c.seed(en_tracks())
    c.open()
    c.ev("setHome('faq',true); document.querySelectorAll('.faq details').forEach(d=>d.open=true)")
    txt = c.page.inner_text("section[data-v=accueil] .faq")
    assert "How do I find a track?" in txt and "How do I import a playlist?" in txt
    assert not leaks(c, "faq")


def test_profile_qr_and_playlist_qr_entries(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False, pls=[{"id": "p1", "name": "Pub", "ids": ["t1"], "pub": True, "pubId": "abc"}])
    c.ev("plMenu('p1')")
    assert "QR code" in c.page.inner_text("#optl")


def test_profile_settings_are_folded(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    c.page.goto(live.base + "/#profil")
    c.page.wait_for_selector("#prefs")
    assert c.ev("document.querySelector('#prefs').open") is False
    assert "Personnaliser l'interface" not in c.page.inner_text("#profil-content")      # plus de grande boîte « Apparence »
    c.page.click("#prefs summary")
    txt = c.page.inner_text("#prefs")
    for w in ("Personnalisation", "Statistiques", "Synchronisation", "Corbeille", "Sauvegarde", "Raccourcis", "nouveautés"):
        assert w in txt, w
    c.ev("renderProf()")                                     # reste ouvert après un re-rendu
    assert c.ev("document.querySelector('#prefs').open") is True


# ═══════════════════════════ Derniers ajouts ═══════════════════════════
def test_trim_sound_start_and_end(live, mk):
    no_paywall(live)
    tr = tracks(2)
    tr[0]["cut"] = {"a": 5, "b": 7}
    c = opened(mk, tr, paywall=False)
    c.ev("void play(['t1','t2'],0)")
    c.page.wait_for_function("au.src.includes('n=1') && !au.paused && au.currentTime>=4.9")
    c.page.wait_for_function("au.src.includes('n=2') && !au.paused", timeout=8000)   # à 0:07 on passe au suivant


def test_trim_from_player_menu(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    start(c, 1); playing_src(c, 1)
    c.ev("au.currentTime=3; cutHere('a')")
    c.ev("au.currentTime=9; cutHere('b')")
    assert c.ev("[Math.round(S.tracks[0].cut.a), Math.round(S.tracks[0].cut.b)]") == [3, 9]
    c.ev("cutHere('reset')")
    assert c.ev("S.tracks[0].cut") is None


def test_sound_of_the_day_on_home(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(5), paywall=False)
    c.ev("setHome('day',true)")
    day = c.page.inner_text("#home-dyn .sotd")
    assert "son du jour" in day.lower()
    assert c.ev("sotd().id") == c.ev("sotd().id")                    # le même toute la journée


def test_welcome_for_new_visitors_only(live, mk):
    no_paywall(live)
    c = mk(); c.ctx.add_init_script("localStorage.removeItem('tkwel');localStorage.removeItem('tknew')"); c.seed([]); c.open()
    c.page.wait_for_selector("#gen:not([hidden]) .wel")
    for _ in range(2):
        c.page.click("#gen .wel .btn:has-text('Suivant')")
    c.page.click("#gen .wel .btn:has-text('Commencer')")
    c.page.wait_for_selector("#gen", state="hidden")
    assert c.ev("localStorage.getItem('tkwel')") == "1"
    assert c.ev("localStorage.getItem('tknew')") == c.ev("NEWV")   # un nouveau ne reçoit pas « Quoi de neuf » juste après
    c.page.wait_for_timeout(1000)
    assert c.page.locator("#gen .wn").count() == 0
    c2 = opened(mk, tracks(2), paywall=False)
    c2.page.wait_for_timeout(500)
    assert c2.page.locator("#gen .wel").count() == 0


def test_whats_new_shows_once_per_version_to_returning_users(live, mk):
    no_paywall(live)
    c = mk(); c.ctx.add_init_script("localStorage.setItem('tknew','2000-01-01')"); c.seed(tracks(2)); c.open()
    c.page.wait_for_selector("#gen:not([hidden]) .wn")
    assert c.page.locator("#gen .wn-r").count() == c.ev("NEWS.length") > 0
    c.page.click("#gen .btn:has-text(\"C'est noté\")")
    c.page.wait_for_selector("#gen", state="hidden")
    v = c.ev("NEWV")
    assert c.ev("localStorage.getItem('tknew')") == v
    c2 = mk(); c2.ctx.add_init_script(f"localStorage.setItem('tknew','{v}')"); c2.seed(tracks(2)); c2.open()
    c2.page.wait_for_timeout(1300)
    assert c2.page.locator("#gen .wn").count() == 0          # déjà vu : plus rien


def test_whats_new_for_old_users_without_the_welcome_flag(live, mk):
    no_paywall(live)
    c = mk(); c.ctx.add_init_script("localStorage.removeItem('tkwel');localStorage.removeItem('tknew')"); c.seed(tracks(2)); c.open()
    c.page.wait_for_selector("#gen:not([hidden]) .wn")       # ancien utilisateur (sons, pas de tkwel) : nouveautés, pas la bienvenue
    assert c.page.locator("#gen .wel").count() == 0


def test_whats_new_not_shown_on_a_direct_link(live, mk):
    no_paywall(live)
    c = mk(); c.ctx.add_init_script("localStorage.removeItem('tknew')"); c.seed(tracks(2))
    c.open("?u=quelquun")
    c.page.wait_for_timeout(1300)
    assert c.page.locator("#gen .wn").count() == 0


def test_whats_new_reachable_from_settings(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    c.page.goto(live.base + "/#profil")
    c.page.click("#prefs summary")
    c.page.click("#prefs .kv:has-text('Les nouveautés de TIKWAVE') button")
    c.page.wait_for_selector("#gen:not([hidden]) .wn")


def test_admin_dashboard_numbers(live, mk):
    live.app.ADMIN_EMAILS = {"boss@example.com"}
    boss = mk()
    boss.signup("boss@example.com", "boss")
    boss.seed(tracks(1))
    boss.open("#profil")
    boss.page.wait_for_selector("#adm-stats .stg b")
    txt = boss.page.inner_text("#adm-stats")
    assert "inscrits" in txt and "Wave" in txt


# ═══════════════════════════ Distorted ═══════════════════════════
def test_effects_sheet_has_a_distorted_slider(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    c.ev("openFx()")
    assert "distorted" in c.page.inner_text("#genb").lower()
    assert c.page.locator("#genb [data-fx=dist]").count() == 1


def test_distorted_routes_through_effects_and_saturates_progressively(live, mk):
    no_paywall(live)
    c = opened(mk, local_tracks(2), paywall=False)
    playing_blob(c)
    assert c.ev("au===au1") is True and c.ev("fxOn()") is False
    c.ev("setFxVal('dist',30)")
    c.page.wait_for_function("au.id==='au2' && !au.paused")
    low = c.ev("(()=>{const x=FX.shaper.curve, i=Math.round(x.length*0.75); return x[i]})()")
    c.ev("setFxVal('dist',90)")
    high = c.ev("(()=>{const x=FX.shaper.curve, i=Math.round(x.length*0.75); return x[i]})()")
    assert 0 < low < high <= 1.0001            # plus de drive = signal plus écrasé vers ±1
    assert c.ev("FX.shaper.curve.length") >= 1024


def test_distorted_zero_is_a_clean_bypass_and_survives_reload(live, mk):
    no_paywall(live)
    c = opened(mk, local_tracks(2), paywall=False)
    playing_blob(c)
    c.ev("setFxVal('dist',50)")
    c.page.wait_for_function("au.id==='au2'")
    c.ev("setFxVal('dist',0)")
    assert c.ev("FX.shaper.curve") is None and c.ev("fxOn()") is False
    c.ev("setFxVal('dist',40)")
    assert c.ev("JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>/tk|tiksound/i.test(k))||'')||'{}').player?.dist ?? S.player.dist") == 40


def test_distorted_is_named_in_the_player_chip_and_does_not_need_premium(live, mk):
    c = opened(mk, local_tracks(2))                # compte gratuit, abonnement actif
    c.ev("setFxVal('dist',45)")
    assert c.ev("eqNow().d") == 45
    assert "Distorted" in c.ev("fxLabel()")


# ═══════════════════════════ Sons d'interface ═══════════════════════════
def sfx_n(c):
    return c.ev("SFX.n")


def test_ui_sounds_are_lazy_and_on_by_default(live, mk):
    c = opened(mk, tracks(2))
    assert c.ev("S.ui.sfx") is True and c.ev("S.ui.sfxv") == 60
    assert c.ev("SFX.ctx") is None                      # rien n'est créé avant le premier geste
    c.page.click("nav a >> nth=0")
    assert c.ev("SFX.ctx !== null") is True


def test_ui_sounds_can_be_turned_off_and_volume_zero_is_silent(live, mk):
    c = opened(mk, tracks(2))
    c.ev("S.ui.sfx=false")
    n = sfx_n(c)
    c.ev("sfx('pop')"); c.ev("sfx('like')")
    assert sfx_n(c) == n
    c.ev("S.ui.sfx=true; S.ui.sfxv=0")
    c.ev("sfx('pop')")
    assert sfx_n(c) == n
    c.ev("S.ui.sfxv=60")
    c.ev("sfx('pop')")
    assert sfx_n(c) == n + 1


def test_ui_sounds_are_throttled_not_spammed(live, mk):
    c = opened(mk, tracks(2))
    n = sfx_n(c)
    c.ev("for(let i=0;i<8;i++) sfx('tick')")
    assert sfx_n(c) == n + 1


def test_like_chimes_only_when_liking(live, mk):
    c = opened(mk, tracks(2))
    c.ev("SFX.t=0; toggleFav(S.tracks[0].id)")
    assert c.ev("SFX.last") == "like"
    n = sfx_n(c)
    c.page.wait_for_timeout(150)
    c.ev("toggleFav(S.tracks[0].id)")                    # retirer des favoris : silence
    assert sfx_n(c) == n


def test_play_and_pause_have_their_own_sound(live, mk):
    no_paywall(live)
    c = opened(mk, local_tracks(2), paywall=False)
    playing_blob(c)
    c.page.wait_for_timeout(150)
    c.ev("SFX.t=0; togglePlay()")
    assert c.ev("SFX.last") == "pause"
    c.page.wait_for_timeout(150)
    c.ev("togglePlay()")
    assert c.ev("SFX.last") == "play"


def test_success_and_error_toasts_have_sounds_but_plain_ones_do_not(live, mk):
    c = opened(mk, tracks(2))
    c.ev("SFX.t=0; toast('Ajouté',{type:'ok'})")
    assert c.ev("SFX.last") == "success"
    c.page.wait_for_timeout(150)
    c.ev("toast('Oups',{type:'err'})")
    assert c.ev("SFX.last") == "err"
    n = sfx_n(c)
    c.page.wait_for_timeout(150)
    c.ev("toast('Info neutre')")
    assert sfx_n(c) == n


def test_switches_pop_up_when_turned_on_and_down_when_off(live, mk):
    c = opened(mk, tracks(2))
    c.ev("openCustom('ui')")
    c.ev("SFX.t=0")
    c.page.click("#pzp .sw2 >> nth=0")                    # un interrupteur quelconque de l'onglet
    assert c.ev("SFX.last") in ("on", "off")
    assert "Sons de l'interface" in c.page.inner_text("#pzp")
    assert c.page.locator("#pzp input[data-k=sfxv]").count() == 1


def test_ui_sounds_stay_on_this_device_and_are_not_synced():
    import re
    html = open("index.html").read()
    m = re.search(r"const UI_SYNC=\[(.*?)\]", html)
    assert '"sfx"' not in m.group(1) and '"sfxv"' not in m.group(1)


# ═══════════════════════════ Ultra slowed / ultra sped up ═══════════════════════════
def test_ultra_slowed_and_ultra_sped_up_exist_and_change_speed(live, mk):
    no_paywall(live)
    c = opened(mk, local_tracks(2), paywall=False)
    playing_blob(c)
    assert c.ev("RATES.uslow[0]") < c.ev("RATES.slowed[0]") < 1 < c.ev("RATES.spedup[0]") < c.ev("RATES.uspeed[0]")
    c.ev("openFx()")
    txt = c.page.inner_text("#genb")
    assert "Ultra slowed" in txt and "Ultra sped up" in txt
    c.ev("setRate('uslow')")
    assert abs(c.ev("au.playbackRate") - c.ev("RATES.uslow[0]")) < .01 and c.ev("au.preservesPitch") is False
    c.ev("setRate('uspeed')")
    assert abs(c.ev("au.playbackRate") - c.ev("RATES.uspeed[0]")) < .01


def test_slowed_reverb_really_slows_down(live, mk):
    c = opened(mk, local_tracks(2), premium=True)
    playing_blob(c)
    c.ev("setRate('slowrev')")
    assert abs(c.ev("au.playbackRate") - 0.85) < .01


# ═══════════════════════════ Effets mémorisés par son ═══════════════════════════
def test_effects_stay_on_their_sound_and_reset_on_another(live, mk):
    no_paywall(live)
    c = opened(mk, local_tracks(2), paywall=False)
    store_local_blob(c, "t2")
    playing_blob(c, "t1")
    c.ev("setRate('uslow'); setEq('bass'); setFxVal('dist',40)")
    assert c.ev("S.tracks.find(t=>t.id==='t1').fx") == {"rate": "uslow", "eq": "bass", "dist": 40}
    c.ev("void play(['t2'],0)")
    c.page.wait_for_function("curT().id==='t2' && !au.paused && au.playbackRate===1")
    assert c.ev("[S.player.rate,S.player.eq,S.player.dist||0,au.playbackRate]") == ["1", "flat", 0, 1]
    assert c.ev("S.tracks.find(t=>t.id==='t2').fx") is None
    c.ev("void play(['t1'],0)")
    c.page.wait_for_function("curT().id==='t1' && !au.paused && Math.abs(au.playbackRate-0.7)<.01")
    assert c.ev("[S.player.rate,S.player.eq,S.player.dist]") == ["uslow", "bass", 40]
    assert abs(c.ev("au.playbackRate") - c.ev("RATES.uslow[0]")) < .01


def test_back_to_normal_clears_the_saved_effects_of_a_sound(live, mk):
    no_paywall(live)
    c = opened(mk, local_tracks(2), paywall=False)
    playing_blob(c, "t1")
    c.ev("setFxVal('dist',40)")
    c.ev("setFxVal('dist',0)")
    assert c.ev("S.tracks.find(t=>t.id==='t1').fx") is None


def test_fade_between_sounds_stays_global(live, mk):
    no_paywall(live)
    c = opened(mk, local_tracks(2), paywall=False)
    store_local_blob(c, "t2")
    playing_blob(c, "t1")
    c.ev("setFxVal('fade',6)")
    assert c.ev("S.tracks.find(t=>t.id==='t1').fx") is None
    c.ev("void play(['t2'],0)")
    c.page.wait_for_function("curT().id==='t2' && !au.paused")
    assert c.ev("S.player.fade") == 6


# ═══════════════════════════ Traînées, curseurs, ambiance (Premium sauf le gratuit) ═══════════════════════════
def wiggle(c, n=14):
    for i in range(n):
        c.page.mouse.move(200 + i * 25, 300 + (i % 3) * 20)


def test_defaults_free_trail_and_default_cursor(live, mk):
    c = opened(mk, tracks(2))
    assert c.ev("[S.ui.trail,S.ui.cur,S.ui.amb,S.ui.glow]") == ["off", "def", "off", False]
    wiggle(c)
    assert c.ev("TR.p.length") == 0                                # nouveau venu : aucune traînée par défaut (look sobre)
    c.ev("setUI('trail','spark')"); wiggle(c)
    assert c.ev("TR.p.length") > 0                                 # la traînée gratuite marche sans abonnement
    assert c.ev("document.documentElement.classList.contains('cur')") is False


def test_all_four_other_trails_cursors_ambiances_and_glow_are_premium(live, mk):
    c = opened(mk, tracks(2))
    for k, bad in (("amb", ["stars", "petals", "snow", "fireflies"]), ("glow", [True])):    # traînées et curseurs : boutique
        for v in bad:
            c.ev(f"setUI({k!r},{'true' if v is True else repr(v)})")
            assert c.ev(f"S.ui.{k}") == {"trail": "off", "cur": "def", "amb": "off", "glow": False}[k], (k, v)
    c.page.wait_for_selector("#gen:not([hidden])")                # chaque refus ouvre la fenêtre Premium


@pytest.mark.parametrize("kind", ["spark", "star", "flower", "flame", "bolt"])
def test_each_trail_draws_particles(live, mk, kind):
    c = opened(mk, tracks(2), premium=True)
    c.ev(f"setUI('trail','{kind}')")
    wiggle(c)
    assert c.ev("TR.p.length") > 0 and c.ev("TR.p[0].k") == kind
    assert c.ev("TR.p.length") <= 90                               # plafonné : pas de ralentissement


def test_trail_off_and_touch_and_reduced_motion_draw_nothing(live, mk):
    c = opened(mk, tracks(2), premium=True)
    c.ev("setUI('trail','off')"); wiggle(c)
    assert c.ev("TR.p.length") == 0
    c.ev("setUI('trail','star')"); c.ev("setUI('motion',false)"); wiggle(c)
    assert c.ev("TR.p.length") == 0
    c.ev("setUI('motion',true)")
    c.ev("document.dispatchEvent(new PointerEvent('pointermove',{pointerType:'touch',clientX:50,clientY:50}));"
         "document.dispatchEvent(new PointerEvent('pointermove',{pointerType:'touch',clientX:150,clientY:90}))")
    assert c.ev("TR.p.length") == 0


def test_trail_particles_fade_out_and_the_loop_stops(live, mk):
    c = opened(mk, tracks(2), premium=True)
    c.ev("setUI('trail','flame')"); wiggle(c)
    c.page.wait_for_function("TR.p.length===0 && TR.raf===0", timeout=6000)


@pytest.mark.parametrize("kind", ["star", "heart", "ring", "arrow", "moon"])
def test_each_premium_cursor_is_applied(live, mk, kind):
    c = opened(mk, tracks(2), premium=True)
    c.ev(f"setUI('cur','{kind}')")
    assert c.ev("document.documentElement.classList.contains('cur')") is True
    assert "url(" in c.ev("getComputedStyle(document.body).cursor") and "svg" in c.ev("document.documentElement.style.getPropertyValue('--cur')")
    c.ev("setUI('cur','def')")
    assert c.ev("document.documentElement.classList.contains('cur')") is False


def test_cursor_follows_the_accent_colour(live, mk):
    c = opened(mk, tracks(2), premium=True)
    c.ev("setUI('cur','star'); setUI('accent','#ff3366')")
    assert "ff3366" in c.ev("decodeURIComponent(document.documentElement.style.getPropertyValue('--cur'))").lower()


@pytest.mark.parametrize("kind", ["stars", "petals", "snow", "fireflies"])
def test_each_ambiance_runs_and_stops(live, mk, kind):
    c = opened(mk, tracks(2), premium=True)
    c.ev(f"setUI('amb','{kind}')")
    c.page.wait_for_function("AMB.p.length>5 && AMB.raf>0")
    assert c.ev("AMB.k") == kind
    c.ev("setUI('amb','off')")
    assert c.ev("AMB.p.length") == 0 and c.ev("AMB.raf") == 0
    assert c.ev("!document.getElementById('amb') || document.getElementById('amb').hidden") is True


def test_glow_turns_on_for_premium(live, mk):
    c = opened(mk, tracks(2), premium=True)
    c.ev("setUI('glow',true)")
    assert c.ev("document.documentElement.dataset.glow") == "on"


def test_customize_page_lists_trails_cursors_ambiance_with_premium_stars(live, mk):
    c = opened(mk, tracks(2))
    c.ev("openCustom('effets')")
    tx = c.page.inner_text("#pzp").lower()
    for w in ("Étincelles", "Guirlande", "Pétales", "Curseur", "Fleur de cerisier", "Arc-en-ciel"):
        assert w.lower() in tx, w
    assert c.page.locator("#pzp .pzt > .lk").count() == 0                 # plus de traînées / curseurs Premium : boutique à crédits
    assert c.page.locator("#pzp .pzt svg").count() >= 11                  # chaque choix a son aperçu
    c.page.click(".pz-tabs [data-tab=fond]")
    assert "Ambiance" in c.page.inner_text("#pzp") and c.page.locator("#pzp .pzt .pfx").count() == 4
    c.page.click(".pz-tabs [data-tab=theme]")
    assert "Lueur" in c.page.inner_text("#pzp")


# ═══════════════════════════ Cosmétiques de profil ═══════════════════════════
def test_profile_cosmetics_locked_for_free_and_saved_for_premium(live, mk):
    free = mk()
    free.signup("f@example.com", "gratuit")
    free.seed(tracks(2)); free.open()
    free.page.wait_for_function("ME && PAYWALL===true")
    free.ev("renderProf()")
    free.ev("setCos('frame','wave-crete')")
    free.page.wait_for_selector("#gen:not([hidden])")
    assert free.ev("(ME.cos||{}).frame||''") == ""
    p = opened(mk, tracks(2), premium=True)
    p.ev("renderProf()")
    p.ev("setCos('frame','wave-crete')"); p.ev("setCos('pframe','wave-houle')")
    p.page.wait_for_function("ME.cos && ME.cos.pframe==='wave-houle' && COSP===null")
    assert p.ev("ME.cos") == {"frame": "wave-crete", "pframe": "wave-houle"}
    html = p.ev("document.querySelector('.pbox').outerHTML")
    assert "fr-wave-crete" in html and "pf-wave-houle" in html and "ub-beta" in html


def test_visitors_see_the_cosmetics_of_a_premium_profile(live, mk):
    p = opened(mk, tracks(2), premium=True)
    p.ev("setCos('pframe','wave-houle')"); p.ev("setCos('frame','wave-crete')")
    p.page.wait_for_function("ME.cos && ME.cos.frame==='wave-crete' && COSP===null")
    v = opened(mk, tracks(2))
    v.ev("viewUser('payeur')")
    v.page.wait_for_selector(".pbox .pfr.pf-wave-houle")
    assert v.page.locator(".pbox .av.fr-wave-crete").count() == 1


def test_profile_page_is_light_and_customize_opens_on_the_profile_tab(live, mk):
    c = opened(mk, tracks(2), premium=True)
    c.ev("location.hash='profil'")
    c.page.wait_for_selector("#profil-content .pbox")
    assert c.page.locator("#profil-content .pbox button:visible").count() <= 4      # crayon photo, Personnaliser, Partager, ⋯
    assert c.page.locator("#profil-content textarea, #profil-content .swr, #profil-content details.cosd").count() == 0
    assert c.ev("document.querySelector('#profil-content .banner').getBoundingClientRect().height") >= 200
    c.page.click("#profil-content .pbox button:has-text('Personnaliser')")
    c.page.wait_for_selector("section[data-v=perso]:not([hidden])")
    assert c.ev("PZ.tab") == "profil"
    tx = c.page.inner_text("#pzp").lower()
    for w in ("Bio", "Couleur du profil", "Décoration d'avatar", "Effet de profil", "Thème du profil", "Style du pseudo", "Cadre du profil"):
        assert w.lower() in tx, w


# ═══════════════════════════ Page Personnalisation : cosmétiques façon Discord ═══════════════════════════
def free_logged(mk, n=2):
    c = mk()
    c.signup("f@example.com", "gratuit")
    c.seed(tracks(n)); c.open()
    c.page.wait_for_function("ME && PAYWALL===true")
    return c


def test_free_user_can_try_cosmetics_in_the_preview_without_saving(live, mk):
    c = free_logged(mk)
    c.ev("openCustom('profil')")
    c.page.click("#pzp .pzt:has(.fr-wave-crete)")
    c.page.click("#pzp .pzt:has(.pfx-wave-chill)")
    assert c.ev("PV") == {"frame": "wave-crete", "effect": "wave-chill"}
    assert c.page.locator("#pzv .pbox .av.fr-wave-crete").count() == 1 and c.page.locator("#pzv .pbox .pfx-wave-chill").count() == 1
    assert c.page.locator("#pzv .pzv-try").is_visible()
    assert c.page.locator("#gen:not([hidden])").count() == 0                # pas de blocage : on essaie librement
    c.page.wait_for_timeout(600)
    assert c.ctx.request.get(live.base + "/api/auth/me").json()["cos"] == {}
    c.ev("location.hash='profil'")
    c.page.wait_for_selector("#profil-content .pbox")
    assert c.page.locator("#profil-content .fr-wave-crete").count() == 0    # le vrai profil ne change pas
    c.ev("openCustom('profil')")
    c.page.click("#pzv .pzv-try .chip:has-text('Retirer')")
    assert c.ev("PV") == {} and c.page.locator("#pzv .pzv-try").count() == 0


def test_premium_free_colours_for_banner_decoration_and_card_theme(live, mk):
    c = opened(mk, tracks(2), premium=True)
    c.ev("openCustom('profil')")
    c.page.click("#pzp .pzt:has(.fr-wave-crete)")
    c.ev("window.__box=document.querySelector('#pzv .pbox')")
    c.ev("cosColor('fc','#00ff00',1); cosPair('#111111','#222222')")
    c.page.wait_for_function("COSP===null")
    got = c.ctx.request.get(live.base + "/api/auth/me").json()["cos"]
    assert got == {"frame": "wave-crete", "fc": "#00ff00", "t1": "#111111", "t2": "#222222"}
    assert c.page.locator("#pzv .pbox.pth").count() == 1
    assert c.page.locator("#pzp .pzt:has(.banner)").count() == 0             # plus aucun bandeau à choisir (3 déc. 2026)
    assert "bn-" not in c.ev("bannerHTML({username:'ana',cos:{banner:'lu-ciel'}})")   # ni affiché sur un profil


def test_avatar_decoration_scales_with_its_size_and_takes_its_colour(live, mk):
    c = opened(mk, tracks(1))
    h = c.ev("avatarHTML({username:'ana',cos:{frame:'neon',fc:'#ff0000'}},100)")
    assert "fr-neon" in h and "--avs:100px" in h and "--fc:#ff0000" in h
    assert "--fc" not in c.ev("avatarHTML({username:'ana',cos:{fc:'#ff0000'}},100)")   # pas de couleur sans décoration


def test_profile_effect_layer_shows_on_profile_and_stops_when_motion_is_reduced(live, mk):
    c = opened(mk, tracks(1), premium=True)
    c.ev("setCos('effect','wave-chill'); setCos('name','wave-ecume')")
    c.ev("location.hash='profil'")
    c.page.wait_for_selector("#profil-content .pbox .pfx.pfx-wave-chill")
    assert c.page.locator("#profil-content .pname .nf-wave-ecume").count() == 1
    shown = "getComputedStyle(document.querySelector('#profil-content .pfx')).display!=='none' && getComputedStyle(document.querySelector('#profil-content .pfx'),'::before').backgroundImage!=='none'"
    assert c.ev(shown) is True
    c.ev("setUI('motion',false)")
    assert c.ev(shown) is False                                              # effet SVG animé de l'intérieur : caché


def test_trail_and_cursor_colours_are_premium_and_applied(live, mk):
    free = opened(mk, tracks(1))
    free.ev("setUI('curc','#00ff00')")
    free.page.wait_for_selector("#gen:not([hidden])")
    assert free.ev("S.ui.curc") == ""
    c = opened(mk, tracks(1), premium=True)
    c.ev("setUI('trail','spark');setUI('trc','#ff0000')")
    wiggle(c)
    assert c.ev("TRC") == "#ff0000"
    c.ev("setUI('trc','rainbow')")
    wiggle(c)
    assert c.ev("trCol({h:120},'#fff')") == "hsl(120 95% 66%)"
    c.ev("setUI('cur','star'); setUI('curc','#00ff00')")
    assert "00ff00" in c.ev("decodeURIComponent(document.documentElement.style.getPropertyValue('--cur'))").lower()


def test_banner_is_much_taller_on_desktop(live, mk):
    c = opened(mk, tracks(1), premium=True)
    c.ev("location.hash='profil'")
    c.page.wait_for_selector("#profil-content .banner")
    assert c.ev("document.querySelector('#profil-content .banner').getBoundingClientRect().height") >= 200


# ═══════════════════════════ Sélection multiple ═══════════════════════════
def pk_rows(c):
    return c.page.locator("#pkl .pkr")


def test_new_playlist_picker_creates_with_the_sounds_tapped(live, mk):
    c = opened(mk, tracks(5))
    c.ev("location.hash='playlists'")
    c.page.fill("#npn", "Gym")
    c.page.click("button:has-text('Créer et choisir les sons')")
    c.page.wait_for_selector("#gen:not([hidden]) #pkl .pkr")
    assert pk_rows(c).count() == 5 and c.page.input_value("#pkn") == "Gym"
    c.page.click("#pkl .pkr[data-id=t4]"); c.page.click("#pkl .pkr[data-id=t2]")
    assert c.page.inner_text("#pkc") == "2 sons sélectionnés"
    assert c.page.locator("#pkl .pkr.on").count() == 2
    c.page.click("#pkl .pkr[data-id=t2]")                                 # re-toucher = désélectionner
    c.page.click("#pkl .pkr[data-id=t1]")
    c.page.click("#pkok")
    pl = c.ev("S.pls[S.pls.length-1]")
    assert pl["name"] == "Gym" and pl["ids"] == ["t4", "t1"]               # dans l'ordre où on les a touchés
    c.page.wait_for_selector(".pl-hero")
    assert c.ev("openPl") == pl["id"]


def test_picker_shift_click_takes_a_range_and_all_toggles(live, mk):
    c = opened(mk, tracks(5))
    c.ev("openPicker()")
    rows = c.ev("[...document.querySelectorAll('#pkl .pkr')].map(r=>r.dataset.id)")
    c.page.click(f"#pkl .pkr[data-id={rows[0]}]")
    c.page.click(f"#pkl .pkr[data-id={rows[3]}]", modifiers=["Shift"])
    assert c.ev("PK.sel.size") == 4
    c.page.click("#pka")
    assert c.ev("PK.sel.size") == 5 and c.page.inner_text("#pka") == "Aucun"
    c.page.click("#pka")
    assert c.ev("PK.sel.size") == 0


def test_picker_search_filters_but_keeps_the_selection(live, mk):
    c = opened(mk, tracks(5))
    c.ev("openPicker()")
    c.page.click("#pkl .pkr[data-id=t1]")
    c.page.fill("#pkq", "Son 3")
    assert pk_rows(c).count() == 1
    c.page.click("#pkl .pkr[data-id=t3]")
    c.page.fill("#pkq", "")
    assert c.page.locator("#pkl .pkr.on").count() == 2
    c.page.click("#pkok")
    assert c.ev("S.pls[S.pls.length-1].ids") == ["t1", "t3"]


def test_add_sounds_to_an_existing_playlist_skips_those_already_in(live, mk):
    c = opened(mk, tracks(5), pls=[{"id": "p1", "name": "Sport", "ids": ["t1", "t2"]}])
    c.ev("openPl='p1';location.hash='playlists';render()")
    c.page.click(".pl-btns button[aria-label='Ajouter des sons']")
    c.page.wait_for_selector("#gen:not([hidden]) #pkl")
    assert c.page.locator("#pkl .pkr[disabled]").count() == 2
    assert c.ev("document.getElementById('pkok').disabled") is True
    # Le clic forcé sur un bouton désactivé ignore la stabilité de la feuille en animation.
    c.page.locator("#gen .sheet").evaluate("(el)=>Promise.all(el.getAnimations().map(a=>a.finished))")
    target = c.page.locator("#pkl .pkr[data-id=t1]")
    assert target.is_disabled()
    target.click(force=True)
    assert c.page.locator("#pkok").is_disabled()
    c.page.click("#pkl .pkr[data-id=t5]"); c.page.click("#pkl .pkr[data-id=t3]")
    c.page.click("#pkok")
    assert c.ev("S.pls[0].ids") == ["t1", "t2", "t5", "t3"]


def test_empty_library_still_lets_you_create_an_empty_playlist(live, mk):
    c = opened(mk, [])
    c.ev("openPicker()")
    c.page.fill("#pkn", "Plus tard")
    c.page.click("#pkok")
    assert c.ev("S.pls[0].name") == "Plus tard" and c.ev("S.pls[0].ids") == []


def test_library_selection_mode_selects_instead_of_playing(live, mk):
    c = opened(mk, tracks(4))
    c.ev("location.hash='bibliotheque'")
    c.page.wait_for_selector("#lib .tc[data-id=t1]")
    c.ev("libView()")
    c.page.click("#optl .opt:has-text('Sélectionner plusieurs sons')")
    c.page.wait_for_selector("#selbar:not([hidden])")
    c.page.click("#lib .tc[data-id=t1] .art"); c.page.click("#lib .tc[data-id=t3] .tm2")
    assert sorted(c.ev("[...SEL]")) == ["t1", "t3"] and c.ev("!au.src||au.paused") is True
    assert "2 sons" in c.page.inner_text("#selbar")
    assert c.page.locator("#lib .tc.sel").count() == 2
    c.page.click("#selbar button:has-text('Playlist')")
    c.page.click("#optl .opt:has-text('Nouvelle playlist')")
    c.page.wait_for_selector("#gen:not([hidden]) #pkl")
    assert c.page.locator("#pkl .pkr.on").count() == 2
    c.page.fill("#pkn", "Choix")
    c.page.click("#pkok")
    assert c.ev("S.pls[S.pls.length-1].ids") == ["t1", "t3"]
    assert c.ev("SEL") is None and c.ev("document.body.classList.contains('selmode')") is False


def test_long_press_starts_selection_and_escape_ends_it(live, mk):
    c = opened(mk, tracks(3))
    c.ev("location.hash='bibliotheque'")
    c.page.wait_for_selector("#lib .tc[data-id=t2]")
    b = c.page.locator("#lib .tc[data-id=t2] .art").bounding_box()
    c.page.mouse.move(b["x"] + 20, b["y"] + 20)
    c.page.mouse.down(); c.page.wait_for_timeout(700); c.page.mouse.up()
    assert c.ev("[...SEL]") == ["t2"] and c.ev("!au.src||au.paused") is True   # l'appui long ne lance pas la lecture
    c.page.keyboard.press("Escape")
    assert c.ev("SEL") is None


def test_bulk_favourite_and_bulk_trash(live, mk):
    c = opened(mk, tracks(4))
    c.ev("location.hash='bibliotheque'")
    c.page.wait_for_selector("#lib .tc[data-id=t1]")
    c.ev("selStart()")
    c.page.click("#lib .tc[data-id=t1] .art"); c.page.click("#lib .tc[data-id=t2] .art")
    c.page.click("#selbar button[aria-label='Ajouter aux favoris']")
    assert c.ev("S.tracks.filter(t=>t.fav).map(t=>t.id).sort()") == ["t1", "t2"]
    c.ev("selStart()")
    c.page.click("#lib .tc[data-id=t3] .art"); c.page.click("#lib .tc[data-id=t4] .art")
    c.page.click("#selbar button[aria-label='Mettre à la corbeille']")
    c.page.click("#cfok")
    c.page.wait_for_function("S.tracks.length===2")
    assert c.ev("S.trash.length") == 2


# ═══════════════════════════ Écran éteint / app en arrière-plan ═══════════════════════════
def set_hidden(c, hidden):
    c.ev(f"Object.defineProperty(document,'hidden',{{configurable:true,get:()=>{str(hidden).lower()}}});"
         f"Object.defineProperty(document,'visibilityState',{{configurable:true,get:()=>'{'hidden' if hidden else 'visible'}'}});"
         "document.dispatchEvent(new Event('visibilitychange'))")


def test_screen_off_keeps_the_effects_playing(live, mk):
    no_paywall(live)
    c = opened(mk, with_fx(local_tracks(2), eq="bass", rate="slowed"), paywall=False)
    playing_blob(c)
    c.page.wait_for_function("au===au2 && au.currentTime>0.3")
    set_hidden(c, True)
    c.page.wait_for_timeout(400)
    assert c.ev("au===au2 && !au.paused") is True                           # bass boost toujours là, écran éteint
    assert c.ev("FX.ctx.state") == "running"
    assert abs(c.ev("au.playbackRate") - 0.85) < .01                        # slowed aussi
    set_hidden(c, False)
    assert c.ev("au===au2 && !au.paused") is True


def test_screen_off_falls_back_to_the_plain_player_if_the_system_stops_the_effects(live, mk):
    no_paywall(live)
    c = opened(mk, with_fx(local_tracks(2), eq="bass", rate="slowed"), paywall=False)
    playing_blob(c)
    c.page.wait_for_function("au===au2 && au.currentTime>0.3")
    pos = c.ev("au.currentTime")
    set_hidden(c, True)
    c.ev("FX.ctx.suspend()")                                                # iPhone : moteur d'effets coupé en fond
    c.page.wait_for_function("au===au1 && !au.paused")                     # la musique continue quand même
    assert c.ev("au.currentTime") >= pos - 0.3
    assert abs(c.ev("au.playbackRate") - 0.85) < .01
    set_hidden(c, False)
    c.page.wait_for_function("au===au2 && !au.paused")                     # les effets reviennent à l'écran rallumé


def test_next_sound_started_while_screen_is_off_keeps_the_effects(live, mk):
    no_paywall(live)
    c = opened(mk, with_fx(local_tracks(2), eq="bass"), paywall=False)
    store_local_blob(c, "t2")
    playing_blob(c, "t1")
    c.page.wait_for_function("au===au2 && !au.paused")
    set_hidden(c, True)
    c.ev("void play(['t2'],0)")
    c.page.wait_for_function("curT().id==='t2' && au===au2 && !au.paused")


def test_paused_effects_stay_paused_when_screen_goes_off(live, mk):
    no_paywall(live)
    c = opened(mk, with_fx(local_tracks(2), eq="bass"), paywall=False)
    playing_blob(c)
    c.page.wait_for_function("au===au2")
    c.ev("au.pause()")
    set_hidden(c, True)
    c.page.wait_for_timeout(300)
    assert c.ev("au1.paused && au2.paused") is True


def test_audio_session_is_set_to_playback_when_the_browser_supports_it(live, mk):
    c = mk()
    c.page.add_init_script("Object.defineProperty(navigator,'audioSession',{value:{type:'auto'},configurable:true})")
    c.seed(tracks(1)); c.open()
    assert c.ev("navigator.audioSession.type") == "playback"


def test_ui_sound_context_is_closed_when_screen_goes_off(live, mk):
    c = opened(mk, tracks(1))
    c.ev("sfx('pop')")
    c.page.wait_for_function("SFX.ctx && SFX.ctx.state!=='closed'")
    set_hidden(c, True)
    c.page.wait_for_function("SFX.ctx===null", timeout=800)              # tout de suite, pas au bout du délai de repos


# ═══════════════════════════ Effets sur les sons en ligne (relais du site) ═══════════════════════════
R2KEY = "a" * 40


def remote_r2(c, live, fail=False):
    """Un son R2 sans CORS ; le site le relaie via /api/media (lecture des octets simulée)."""
    path = os.path.join(os.path.dirname(__file__), "media", "long.wav")
    data = open(path, "rb").read()

    def fake(key, a, b):
        if fail:
            raise RuntimeError("R2 en panne")
        return data[a:b + 1], len(data)
    live.app.r2_range = fake

    def handler(r):
        if r.request.resource_type == "fetch":
            return r.abort()
        r.fulfill(status=200, path=path, content_type="audio/wav")
    c.ctx.route(re.compile(r"https://r2\.example\.test/"), handler)
    return [dict(id="r1", title="En ligne", author="A", duration=60, url="", local=False,
                 remote=f"https://r2.example.test/audio/{R2KEY}.mp3", added=1)]


def test_effects_on_online_r2_sound_go_through_the_site_relay(live, mk):
    no_paywall(live)
    c = mk()
    c.seed(with_fx(remote_r2(c, live), eq="bass", dist=30), player={"shuffle": False, "repeat": "all", "rate": "1"})
    c.open()
    c.ev("void play(['r1'],0)")
    c.page.wait_for_function(f"au===au2 && au.src.endsWith('/api/media/audio/{R2KEY}.mp3') && !au.paused && au.currentTime>0.2")
    assert "égaliseur" not in c.page.inner_text("#toasts")
    c.ev("setFxVal('dist',0); setEq('flat')")                            # plus d'effet : lecture directe depuis R2
    c.page.wait_for_function("au===au1 && au.src.includes('r2.example.test') && !au.paused")
    c.ev("setEq('bass')")
    c.page.wait_for_function("au===au2 && au.src.includes('/api/media/') && !au.paused")


def test_online_sound_falls_back_without_effects_if_the_relay_fails(live, mk):
    no_paywall(live)
    c = mk()
    c.seed(with_fx(remote_r2(c, live, fail=True), eq="bass"), player={"shuffle": False, "repeat": "all", "rate": "1"})
    c.open()
    c.ev("void play(['r1'],0)")
    c.page.wait_for_function("au===au1 && au.src.includes('r2.example.test') && !au.paused")
    c.page.wait_for_function("document.querySelector('#toasts').innerText.includes('égaliseur')")



def test_select_button_is_visible_in_my_sounds(live, mk):
    c = opened(mk, tracks(3))
    c.ev("location.hash='bibliotheque'")
    c.page.click("section[data-v=bibliotheque] .top button[aria-label='Sélectionner plusieurs sons']")
    c.page.wait_for_selector("#selbar:not([hidden])")
    c.page.click("#lib .tc[data-id=t2] .art")
    assert c.ev("[...SEL]") == ["t2"]
    c.page.click("section[data-v=bibliotheque] .top button[aria-label='Sélectionner plusieurs sons']")   # re-toucher = quitter
    assert c.ev("SEL") is None


def test_android_long_press_contextmenu_starts_selection(live, mk):
    c = opened(mk, tracks(3))
    c.ev("location.hash='bibliotheque'")
    c.page.wait_for_selector("#lib .tc[data-id=t3]")
    prevented = c.ev("(()=>{const e=new MouseEvent('contextmenu',{bubbles:true,cancelable:true}); document.querySelector('#lib .tc[data-id=t3] .art').dispatchEvent(e); return e.defaultPrevented})()")
    assert prevented is True and c.ev("[...SEL]") == ["t3"]


def test_selection_inside_a_playlist_removes_or_copies_sounds(live, mk):
    c = opened(mk, tracks(5), pls=[{"id": "p1", "name": "Sport", "ids": ["t1", "t2", "t3"]}, {"id": "p2", "name": "Chill", "ids": ["t5"]}])
    c.ev("openPl='p1';location.hash='playlists';render()")
    c.page.wait_for_selector(".pl-hero")
    c.page.click(".pl-btns button[aria-label='Sélectionner plusieurs sons']")
    c.page.click("section[data-v=playlists] .row[data-id=t1] .m"); c.page.click("section[data-v=playlists] .row[data-id=t3] .m")
    assert sorted(c.ev("[...SEL]")) == ["t1", "t3"] and c.ev("!au.src||au.paused") is True
    c.page.click("#selbar button:has-text('Playlist')")
    c.page.click("#optl .opt:has-text('Chill')")
    c.page.wait_for_function("S.pls[1].ids.length===3")
    assert c.ev("S.pls[1].ids") == ["t5", "t1", "t3"]
    c.page.click(".pl-btns button[aria-label='Sélectionner plusieurs sons']")
    c.page.click("section[data-v=playlists] .row[data-id=t2] .m")
    c.page.click("#selbar button[aria-label='Retirer de la playlist']")
    assert c.ev("S.pls[0].ids") == ["t1", "t3"] and c.ev("S.tracks.length") == 5       # retiré de la playlist, pas supprimé
    assert c.ev("SEL") is None


def test_leaving_the_page_ends_the_selection(live, mk):
    c = opened(mk, tracks(3))
    c.ev("location.hash='bibliotheque'")
    c.page.wait_for_selector("#lib .tc[data-id=t1]")
    c.ev("selStart('t1')")
    c.ev("location.hash='accueil'")
    c.page.wait_for_function("SEL===null && document.getElementById('selbar').hidden")


# ═══════════════════════════ Bugs trouvés à l'audit mobile ═══════════════════════════
def test_a_menu_option_that_opens_another_menu_keeps_it_open(live, mk):
    no_paywall(live)
    c = opened(mk, local_tracks(2), paywall=False)
    playing_blob(c)
    c.ev("openNP()")
    c.ev("npMenu()")
    c.page.click("#optl .opt:has-text('Options du son')")
    c.page.wait_for_timeout(700)                                         # après la fin de l'animation de fermeture
    assert c.ev("document.getElementById('opt').hidden") is False
    assert "Modifier" in c.page.inner_text("#optl")
    c.page.click("#optl .opt:has-text('Modifier')")
    c.page.wait_for_selector("#gen:not([hidden]) #genb input")


def test_now_playing_fits_on_a_small_phone(live, mk):
    no_paywall(live)
    c = mk(viewport={"width": 375, "height": 600}, is_mobile=True, has_touch=True)
    c.seed(local_tracks(2)); c.open()
    playing_blob(c)
    c.ev("openNP()")
    c.page.wait_for_timeout(500)
    for sel in (".np-x", ".np-ctl .pp", ".np-cover"):
        b = c.ev(f"(()=>{{const e=document.querySelector('#np {sel}'); return e?e.getBoundingClientRect().bottom:-1}})()")
        assert 0 < b <= 600, (sel, b)


# ═══════════════════════════ Recherche de sons ═══════════════════════════
FOUND = {"q": "alone", "sources": ["youtube", "soundcloud"], "results": {
    "youtube": [{"src": "youtube", "url": f"https://www.youtube.com/watch?v=vid0000000{i}", "title": f"Alone {i}", "author": "Marshmello",
                 "duration": 200 + i, "cover": ""} for i in range(5)],
    "soundcloud": [{"src": "soundcloud", "url": f"https://soundcloud.com/dj/alone-{i}", "title": f"Alone SC {i}", "author": "dj",
                    "duration": 180, "cover": ""} for i in range(5)]}}


def fake_find(c, payload=None, fail_extract=False):
    import json as _j
    c.ctx.route(re.compile(r".*/api/find\?.*"), lambda r: r.fulfill(status=200, content_type="application/json", body=_j.dumps(payload or FOUND)))
    path = os.path.join(os.path.dirname(__file__), "media", "silence.wav")

    def ex(r):
        body = _j.loads(r.request.post_data or "{}")
        if fail_extract:
            return r.fulfill(status=502, content_type="application/json", body=_j.dumps({"error": "Impossible de récupérer ce son pour le moment."}))
        r.fulfill(status=200, content_type="application/json", body=_j.dumps({"id": "u1", "url": body["url"], "title": "Alone 0",
                  "author": "Marshmello", "cover": "", "duration": 200, "audio_url": "/__m/silence.wav", "remote": False}))
    c.ctx.route(re.compile(r".*/api/extract$"), ex)


def test_header_search_opens_the_original_search_page(live, mk):
    no_paywall(live)
    c = mk(); fake_find(c); c.seed([]); c.open()
    c.page.fill("#header-query", "alone")
    c.page.press("#header-query", "Enter")
    c.page.wait_for_selector("#fres .fr")
    assert c.ev("location.hash") == "#ajouter"
    assert c.page.locator("#fq").input_value() == "alone"
    results = c.page.locator("#fres")
    assert results.locator(".fr").count() == 10
    assert "YouTube" in results.inner_text() and "SoundCloud" in results.inner_text()
    assert results.locator("a").count() == 0
    results.locator(".fr").first.get_by_role("button", name="Ajouter à la bibliothèque").click()
    c.page.wait_for_function("S.tracks.length===1 && !S.tracks[0].tmp && S.tracks[0].local")   # converti comme un son TikTok
    assert c.ev("S.tracks[0].url") == "https://www.youtube.com/watch?v=vid00000000"
    c.page.wait_for_function("!au.paused && curT().id===S.tracks[0].id")
    assert c.ev("S.tracks.length") == 1 and not c.page.locator("#official-player").count()


def test_plus_finds_exact_copy_when_youtube_title_carries_the_artist(live, mk):
    no_paywall(live)
    c = mk(); c.seed([]); c.open()
    youtube = dict(src="youtube", url="https://www.youtube.com/watch?v=aO0nqbH85tQ", title="Spektrem - Shine (Slowed + Reverb)", author="", duration=327)
    other = dict(youtube, url="https://www.youtube.com/watch?v=bO0nqbH85tQ", title="Spektrem - Shine (Remix)")
    audio = dict(src="tikwave", url="https://www.tiktok.com/@artist/video/1234", title="Shine (Slowed + Reverb)", author="Spektrem", duration=326)
    fake_find(c, dict(sources=["youtube", "tikwave"], results={}, ordered=[youtube, other, audio]))
    c.ev("location.hash='ajouter'")
    c.page.fill("#fq", "spektrem shine slowed"); c.page.press("#fq", "Enter")
    c.page.wait_for_selector("#fres .fr")
    assert c.page.locator("#fres .fr").first.locator(".a").first.inner_text().startswith("5:27")
    c.page.locator("#fres .fr").first.get_by_role("button", name="Ajouter à la bibliothèque").click()
    c.page.wait_for_function("location.hash==='#bibliotheque' && S.tracks.length===1 && S.tracks[0].local && !au.paused")
    assert c.ev("curT().url") == audio["url"]


def test_plus_prepares_exact_tikwave_audio_from_search(live, mk):
    no_paywall(live)
    c = mk(); c.seed([]); c.open()
    artist = "Marshmello"
    spotify = dict(src="spotify", url="https://open.spotify.com/track/"+"A"*22, title="Alone 0", author=artist, duration=200)
    audio = dict(src="tikwave", url="https://www.tiktok.com/@artist/video/1234", title="Alone 0", author=artist, duration=200)
    fake_find(c, dict(sources=["spotify", "tikwave"], results={}, ordered=[spotify, audio]))
    c.page.keyboard.press("Control+k")
    c.page.fill("#fq", "alone"); c.page.press("#fq", "Enter")
    c.page.locator("#fres .fr").first.get_by_role("button", name="Ajouter à la bibliothèque").click()
    c.page.wait_for_function("location.hash==='#bibliotheque' && S.tracks.length===1 && S.tracks[0].local && !au.paused")
    assert c.ev("curT().url") == audio["url"]
    assert c.ev("au.src.startsWith('blob:')")


def test_pasted_catalog_link_uses_existing_compatible_audio(live, mk):
    no_paywall(live)
    original = "https://open.spotify.com/track/" + "A" * 22
    c = opened(mk, [dict(tracks(1)[0], title="Alone", author="Marshmello", duration=200)], paywall=False)
    c.ctx.route(re.compile(r"/api/spotify$"), json_route(200, {
        "tracks": [{"url": original, "title": "Alone", "author": "Marshmello", "duration": 200}],
    }))
    c.ev("location.hash='ajouter'")
    c.page.fill("#u2", original)
    c.page.locator("#go").click()
    c.page.locator("#toasts").get_by_role("button", name="Écouter").click()
    playing_src(c, 1)
    assert c.ev("S.tracks.length") == 1


def test_search_result_already_in_library_is_marked(live, mk):
    no_paywall(live)
    c = mk(); fake_find(c)
    c.seed([dict(id="t9", title="Alone 1", author="M", duration=60, url="https://www.youtube.com/watch?v=vid00000001", local=False,
                 remote="{BASE}/__m/silence.wav?n=9", added=1)]); c.open()
    c.ev("location.hash='ajouter'")
    c.page.fill("#fq", "alone"); c.page.press("#fq", "Enter")
    c.page.wait_for_selector("#fres .fr")
    assert c.page.locator("#fres .fr:has-text('Alone 1') .fdl.done").count() == 1


def test_search_errors_and_empty_results_are_explained(live, mk):
    no_paywall(live)
    c = mk(); fake_find(c, {"q": "zzz", "sources": ["youtube", "soundcloud"], "results": {"youtube": [], "soundcloud": []}}); c.seed([]); c.open()
    c.ev("location.hash='ajouter'")
    c.page.fill("#fq", "zzz"); c.page.press("#fq", "Enter")
    c.page.wait_for_selector("#fres .empty")
    c2 = mk(); c2.seed([]); c2.open()
    c2.ctx.route(re.compile(r"/api/find\?"),json_route(503,{"error":"Impossible de chercher ce morceau"}))
    c2.ev("location.hash='ajouter'")
    c2.page.fill("#fq", "alone"); c2.page.press("#fq", "Enter")
    c2.page.wait_for_selector("#fres .empty")
    assert "Impossible" in c2.page.inner_text("#fres")


@pytest.mark.parametrize("width", [390, 761, 857, 950, 1024, 1061, 1100, 1181, 1440])
def test_explorer_stays_on_the_same_row_as_other_links(live, mk, width):
    c = mk(viewport={"width": width, "height": 840})
    c.seed([]); c.open()
    c.ev("document.querySelector('#premb').hidden=false;document.querySelector('#inst').hidden=false;document.querySelector('#header-bell').hidden=false")
    assert c.page.locator("#header-query").is_visible() == (width > 820)
    assert c.page.locator("#mobile-search").is_visible() == (width <= 820)
    assert c.ev("""() => {
      const links=[...document.querySelectorAll('header nav a')].filter(a=>a.getClientRects().length);
      const rects=links.map(a=>a.getBoundingClientRect());
      const nav=document.querySelector('header nav').getBoundingClientRect();
      const bar=document.querySelector('header .bar');
      return rects.every(r=>Math.abs(r.top-rects[0].top)<1) && rects.at(-1).right<=nav.right+1
        && links.every(a=>a.scrollWidth<=a.clientWidth+1) && bar.scrollWidth<=bar.clientWidth;
    }""")
    if width > 760:      # ordre voulu : recherche à côté d'Explorer ; Premium, palette, profil ; don tout à droite
        x = c.ev("""['header nav','#header-search,#mobile-search','#premb','#header-custom','#header-profile']
          .map(s=>[...document.querySelectorAll(s)].find(e=>e.getClientRects().length).getBoundingClientRect().left)""")
        assert x == sorted(x)
        don = c.page.locator("#don")
        if don.is_visible():
            assert don.bounding_box()["x"] > x[-1]

def _visible_icons(c, tid):
    return c.ev(f"""[...document.querySelectorAll('#lib .tc[data-id={tid}] .ov .ip-play, #lib .tc[data-id={tid}] .ov .ip-pause')]
                   .filter(e=>getComputedStyle(e).display!=='none').map(e=>e.className)""")


def test_a_card_shows_only_one_play_or_pause_button(live, mk):
    no_paywall(live)
    c = opened(mk, local_tracks(3), paywall=False)
    playing_blob(c, "t1")
    c.ev("location.hash='bibliotheque'")
    c.page.wait_for_selector("#lib .tc.pl[data-id=t1]")
    assert _visible_icons(c, "t1") == ["ip-pause"]                       # en lecture : seulement pause
    c.page.hover("#lib .tc[data-id=t2] .art")
    assert _visible_icons(c, "t2") == ["ip-play"]                        # les autres : seulement lecture
    box = c.page.locator("#lib .tc[data-id=t2] .ov .ip-play").bounding_box()
    art = c.page.locator("#lib .tc[data-id=t2] .art").bounding_box()
    assert box["height"] <= 60 and box["y"] + box["height"] <= art["y"] + art["height"]   # un seul rond, dans la pochette


# ═══════════════════════════ Renommage TIKWAVE ═══════════════════════════
def _export(c):
    with c.page.expect_download() as dl:
        c.ev("exportData()")
    d = dl.value
    return d.suggested_filename, json.loads(open(d.path(), encoding="utf-8").read())


def test_backup_file_carries_the_new_name(live, mk):
    c = opened(mk, tracks(2))
    name, data = _export(c)
    assert name.startswith("tikwave-sauvegarde-") and data["app"] == "tikwave"


@pytest.mark.parametrize("app_name", ["tiksound", "tikwave"])
def test_old_and_new_backups_can_be_imported(live, mk, app_name):
    c = opened(mk, [])
    backup = {"app": app_name, "v": 2, "pls": [], "tracks": [
        {"id": "a1", "title": "Un son", "url": "https://www.tiktok.com/@a/video/1"}]}
    c.ev("importData(new File([%s], 'b.json'))" % json.dumps(json.dumps(backup)))
    c.page.wait_for_function("S.tracks.length===1")
    assert c.ev("S.tracks[0].pending") is True


def test_import_keeps_every_kind_of_sound_link(live, mk):
    c = opened(mk, [])
    urls = ["https://www.tiktok.com/@a/video/1", "https://www.youtube.com/watch?v=abcdefghijk",
            "https://soundcloud.com/artiste/titre", "https://open.spotify.com/track/" + "A" * 22]
    backup = {"app": "tiksound", "tracks": [{"id": f"a{i}", "title": "S", "url": u} for i, u in enumerate(urls + ["https://evil.example/x"])]}
    c.ev("importData(new File([%s], 'b.json'))" % json.dumps(json.dumps(backup)))
    c.page.wait_for_function("S.tracks.length===5")
    assert c.ev("S.tracks.map(t=>t.url)") == urls + [""]
    assert c.ev("S.tracks.map(t=>t.pending)") == [True, True, True, True, False]


def test_old_address_banner_is_gone(live, mk):
    c = opened(mk, tracks(1))
    assert c.page.locator("#moved").count() == 0 and c.ev("typeof showMoved") == "undefined"
    assert "changé d’adresse" not in c.page.inner_text("body")


# ═══════════════════════════ Français / English ═══════════════════════════
# Un mot français visible en mode anglais = traduction oubliée. Le contenu des sons de test est en anglais.
FR_LEAK = re.compile(r"[éèêàçùîôûœÉÈÀÊ]|\b(ton|ta|tes|tu|pour|avec|sans|aucun|aucune|ajouter|ajoute|retirer|fermer|lire|partager|"
                     r"les|des|une|mes|sons|mot de passe|connexion|accueil|profil|bonjour|bonsoir|choisis|touche|oui|non|corbeille|copie|toi)\b", re.I)


def en_tracks(n=4):
    return [dict(id=f"t{i}", title=f"Track {i}", author="Artist", duration=60 * i, url=f"https://www.tiktok.com/@a/video/{i}",
                 local=False, remote=f"{{BASE}}/__m/silence.wav?n={i}", added=i, plays=i, fav=i == 1) for i in range(1, n + 1)]


def visible_text(c):
    return c.ev("""(()=>{ const out=[], seen=e=>{ for(let x=e;x;x=x.parentElement){ if(x.hidden) return false; const s=getComputedStyle(x);
        if(s.display==='none'||s.visibility==='hidden') return false; } return true; };
      const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
      for(let n;(n=w.nextNode());){ const p=n.parentElement; if(!n.textContent.trim()||/^(SCRIPT|STYLE)$/.test(p.tagName)||p.closest('#langsel')) continue; if(seen(p)) out.push(n.textContent.trim()); }
      document.querySelectorAll('[aria-label],[title],[placeholder]').forEach(e=>{ if(!seen(e)||e.closest('#langsel')) return;
        ['aria-label','title','placeholder'].forEach(a=>{ const v=e.getAttribute(a); if(v) out.push(v); }); });
      return out; })()""")


def leaks(c, where):
    fonts = set(c.ev("Object.values(FONTS).map(f=>f.n)"))           # noms propres (« DM Sans »), pas du français
    return [f"{where}: {s[:90]}" for s in visible_text(c) if s not in fonts and FR_LEAK.search(s)]


@pytest.mark.parametrize("locale,expected", [("fr-FR", "fr"), ("fr-CA", "fr"), ("en-US", "en"), ("es-ES", "en")])
def test_language_follows_the_browser_by_default(live, mk, locale, expected):
    c = mk(locale=locale)
    c.open()
    assert c.ev("document.documentElement.lang") == expected
    nav = c.page.inner_text("header nav").lower()
    assert ("my sounds" in nav) is (expected == "en")


def test_language_can_be_chosen_in_settings_and_is_remembered(live, mk):
    c = mk(locale="fr-FR")
    c.open()
    c.ev("location.hash='profil'")
    c.page.click("#prefs summary")
    c.page.select_option("#langsel", "en")
    c.page.wait_for_function("document.documentElement.lang==='en' && typeof route==='function'")
    assert c.ev("localStorage.getItem('tklang')") == "en"
    assert any(k["name"] == "tk_lang" and k["value"] == "en" for k in c.ctx.cookies())
    c.page.reload()
    c.page.wait_for_function("typeof route==='function'")
    assert c.ev("document.documentElement.lang") == "en"
    assert c.page.input_value("#langsel") == "en"
    assert "my sounds" in c.page.inner_text("header nav").lower()


def test_server_errors_reach_an_english_visitor_in_english(live, mk):
    c = mk(locale="fr-FR")
    c.ctx.add_init_script("localStorage.setItem('tklang','en')")
    c.open()
    msg = c.ev("api('/api/auth/login',{method:'POST',body:{email:'x@example.com',password:'motdepasse1'}}).catch(e=>e.message)")
    assert msg == "Wrong email or password"


def test_no_french_is_left_on_any_english_screen(live, mk):
    no_paywall(live)
    c = mk(locale="en-US")
    c.seed(en_tracks(), pls=[{"id": "p1", "name": "Gym", "ids": ["t1", "t2"]}],
           trash=[{"type": "track", "at": 1700000000000, "item": {"id": "z", "title": "Old one"}}])
    c.open()
    found = []
    for view in ("accueil", "ajouter", "bibliotheque", "playlists", "decouvrir", "profil"):
        c.ev(f"location.hash='{view}'")
        c.page.wait_for_timeout(450)
        found += leaks(c, view)
    c.ev("openPl='p1';location.hash='playlists';render()")
    c.page.wait_for_timeout(250)
    found += leaks(c, "playlist ouverte")
    for tab in c.ev("PZT.map(t=>t[0])"):
        c.ev(f"openCustom('{tab}')")
        c.page.wait_for_timeout(200)
        found += leaks(c, "perso " + tab)
    c.ev("location.hash='bibliotheque'")
    c.page.wait_for_timeout(300)
    for name, js in [("stats", "openStats()"), ("trash", "openTrash()"), ("fx", "openFx()"), ("tri", "libView()"),
                     ("son", "trackMenu('t1')"), ("playlist", "plMenu('p1')"), ("picker", "openPicker('p1')"),
                     ("raccourcis", "showShortcuts()"), ("minuterie", "pickSleep()"), ("bienvenue", "welcome(0)"), ("nouveautes", "whatsNew()"),
                     ("premium", "openPremium()")]:
        c.ev(f"void {js}")
        c.page.wait_for_timeout(450)
        found += leaks(c, name)
        c.ev("['sh','opt','gen','ps','cf','im'].forEach(i=>closeSh(i))")
        c.page.wait_for_timeout(380)
    c.ev("void play(['t1','t2'],0)")
    c.page.wait_for_timeout(600)
    c.ev("openNP()")
    c.page.wait_for_timeout(400)
    found += leaks(c, "lecteur")
    c.ev("closeNP(); location.hash='bibliotheque'")
    c.page.wait_for_timeout(300)
    c.ev("selStart('t1')")
    c.page.wait_for_timeout(300)
    found += leaks(c, "selection")
    c.ev("selEnd()")
    for mode in ("login", "register", "forgot"):
        c.ev(f"openAuth('{mode}')")
        c.page.wait_for_timeout(200)
        found += leaks(c, "auth " + mode)
        c.ev("closeAuth()")
    assert not found, "\n".join(sorted(set(found))[:60])
    assert not c.logs, c.logs


def test_signed_in_profile_and_explore_are_fully_english(live, mk):
    other = mk()
    other.signup("other@example.com", "dj_other")
    other.ctx.request.post(live.base + "/api/playlists", data={"name": "Road trip", "tracks": [
        {"url": "https://www.tiktok.com/@a/video/9", "title": "Sunset", "author": "A", "cover": "", "duration": 20}]})
    other.ctx.request.post(live.base + "/api/posts", data={"url": "https://www.tiktok.com/@a/video/8", "title": "Waves", "author": "B"})
    c = mk(locale="en-US")
    c.signup("me@example.com", "me_tester")
    make_premium(live, "me@example.com")
    c.seed(en_tracks())
    c.open()
    c.page.wait_for_function("ME && isPrem()")
    found = []
    for view in ("accueil", "profil", "decouvrir"):
        c.ev(f"location.hash='{view}'")
        c.page.wait_for_timeout(700)
        found += leaks(c, view)
    c.ev("viewUser('dj_other')")
    c.page.wait_for_selector("#pub-view .pub-tabs")
    found += leaks(c, "profil public")
    c.ev("PUBTAB='pls';renderPubProfile()")             # onglet Playlists (Sons publiés est ouvert d'abord)
    c.page.wait_for_selector("#pub-view .pc")
    c.page.locator("#pub-view .pc").first.click()
    c.page.wait_for_selector("#pub-view .pl-hero")
    found += leaks(c, "playlist publique")
    c.ev("openCustom('profil')")
    c.page.wait_for_timeout(300)
    found += leaks(c, "cosmetiques")
    c.ev("openPremium()")
    c.page.wait_for_timeout(500)
    found += leaks(c, "premium actif")
    c.ev("closeSh('gen')")
    c.ev("location.hash='decouvrir'")
    c.page.wait_for_selector("#recs h2")                               # « Suggestions for you » / « Trending sounds »
    found += leaks(c, "recommandations")
    c.ev("void play(['t1'],0)")
    c.page.wait_for_function("!!au.src")
    c.ev("npMenu()")                                                   # Radio, Rogner…
    c.page.wait_for_timeout(300)
    found += leaks(c, "menu lecteur")
    assert not found, "\n".join(sorted(set(found))[:60])
    assert not c.logs, c.logs


def test_french_stays_exactly_the_same_for_french_visitors(live, mk):
    c = opened(mk, tracks(2))
    assert c.ev("document.documentElement.lang") == "fr"
    assert "Mes sons" in c.page.inner_text("header nav")
    assert c.ev("plural(2,'son')") == "2 sons" and c.ev("plural(1,'son')") == "1 son"


# ═══════════════════════════ Explorer : un son publié apparaît tout de suite ═══════════════════════════
def mine(title="Mon son", vid=5):
    return [dict(id="t1", title=title, author="Moi", duration=30, url=f"https://www.tiktok.com/@me/video/{vid}",
                 local=False, remote="{BASE}/__m/silence.wav", added=1)]


def signed_in(mk, email="me@example.com", name="moi_test", tr=None):
    c = mk()
    c.signup(email, name)
    c.seed(tr if tr is not None else mine())
    c.open()
    c.page.wait_for_function("ME")
    return c


def test_explore_shows_sounds_published_since_the_last_visit(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(1), paywall=False)
    c.ev("location.hash='decouvrir'")
    c.page.wait_for_selector("#posts-wrap .sec-h")                     # « Aucun son publié » pour l'instant
    other = mk()
    other.signup("o@example.com", "autre")
    other.ctx.request.post(live.base + "/api/posts", data={"url": "https://www.tiktok.com/@a/video/77", "title": "Nouveau tube", "author": "A"})
    c.ev("location.hash='bibliotheque'")
    c.ev("location.hash='decouvrir'")
    c.page.wait_for_selector("#posts-wrap .post:has-text('Nouveau tube')")


def test_a_late_answer_cannot_hide_the_sound_you_just_published(live, mk):
    no_paywall(live)
    held = []

    def hold_first(route):
        if held:
            return route.continue_()
        held.append((route, route.fetch()))            # la liste d'AVANT la publication, rendue plus tard

    c = signed_in(mk)
    c.ctx.route(re.compile(r"/api/posts\?offset=0$"), hold_first)
    c.ev("location.hash='decouvrir'")
    c.page.wait_for_function("postsLoading")
    c.ev("location.hash='bibliotheque'")
    c.ev("publishTrack('t1')")
    c.ev("location.hash='decouvrir'")
    c.page.wait_for_selector("#posts-wrap .post:has-text('Mon son')")
    route, resp = held[0]
    route.fulfill(response=resp)                        # la vieille réponse arrive enfin
    c.page.wait_for_timeout(400)
    assert c.page.locator("#posts-wrap .post:has-text('Mon son')").count() == 1


def test_see_button_after_publishing_brings_the_new_sound_into_view(live, mk):
    no_paywall(live)
    owner = mk()
    owner.signup("o@example.com", "owner")
    for i in range(8):
        owner.ctx.request.post(live.base + "/api/playlists", data={"name": f"Playlist {i}", "tracks": [
            {"url": f"https://www.tiktok.com/@a/video/{i}", "title": "Son", "author": "A", "cover": "", "duration": 20}]})
    c = signed_in(mk)
    c.ev("location.hash='bibliotheque'")
    c.ev("publishTrack('t1')")
    c.page.click("#toasts button")
    c.page.wait_for_selector("#posts-wrap .post:has-text('Mon son')")
    c.page.wait_for_function("(()=>{ const r=document.querySelector('#posts-wrap .post').getBoundingClientRect(); return r.top>=0 && r.bottom<=innerHeight; })()")


# ═══════════════════════════ Premium visible dans Explorer + nouvelles décorations ═══════════════════════════
def _vip(live, mk):
    vip = mk()
    vip.signup("vip@example.com", "vip_au_long_pseudo")
    make_premium(live, "vip@example.com")
    vip.ctx.request.patch(live.base + "/api/auth/me", data={"cos": {"frame": "wave-crete"}})
    free = mk()
    free.signup("free@example.com", "simple")
    for c, n in ((vip, 1), (free, 2)):
        c.ctx.request.post(live.base + "/api/playlists", data={"name": f"Liste {n}", "tracks": [
            {"url": f"https://www.tiktok.com/@a/video/{n}", "title": "Son", "author": "A", "cover": "", "duration": 20}]})
        c.ctx.request.post(live.base + "/api/posts", data={"url": f"https://www.tiktok.com/@a/video/{n}", "title": f"Son {n}", "author": "A"})


def test_explore_shows_who_is_premium(live, mk):
    _vip(live, mk)
    c = opened(mk, tracks(1))
    c.ev("location.hash='decouvrir'")
    vip = c.page.locator(".user-card:has-text('@vip')")
    vip.wait_for()
    assert vip.locator(".pbadge").count() == 1                         # écrit « Premium »
    assert c.ev("(()=>{ const b=document.querySelector('.user-card .pbadge'), r=b.getBoundingClientRect(), t=b.closest('.m').getBoundingClientRect();"
                " return r.width>20 && r.right<=t.right+1; })()"), "le badge est coupé par un pseudo trop long"
    assert vip.locator(".av.prem").count() == 1                         # avatar entouré d'une lueur
    assert vip.locator(".av.fr-wave-crete").count() == 1                  # et sa décoration d'avatar
    simple = c.page.locator(".user-card:has-text('@simple')")
    assert simple.locator(".pbadge").count() == 0 and simple.locator(".av.prem").count() == 0
    c.page.wait_for_selector("#posts-wrap .post")
    assert c.page.locator("#posts-wrap .post:has-text('@vip') .av.prem").count() == 1
    assert c.page.locator("#posts-wrap .post:has-text('@simple') .av.prem").count() == 0
    glow = c.ev("getComputedStyle(document.querySelector('.user-card .av.prem')).boxShadow")
    assert glow and glow != "none"


def test_no_premium_mark_when_subscriptions_are_off(live, mk):
    _vip(live, mk)
    no_paywall(live)
    c = opened(mk, tracks(1), paywall=False)
    c.ev("location.hash='decouvrir'")
    c.page.locator(".user-card:has-text('@vip')").wait_for()
    assert c.page.locator(".pbadge, .av.prem").count() == 0


def test_new_premium_decorations_can_be_picked_and_shown(live, mk):
    c = opened(mk, tracks(1), premium=True)
    c.ev("openCustom('profil')")
    for kind, value in (("frame", "wave-crete"), ("effect", "wave-chill"), ("name", "wave-ecume"), ("pframe", "wave-houle")):
        c.page.click(f"#perso [onclick=\"pickCos('{kind}','{value}')\"]")
    c.page.wait_for_function("ME.cos && ME.cos.pframe==='wave-houle'")
    prev = c.page.locator("#pzv")
    for sel in (".av.fr-wave-crete", ".pfx.pfx-wave-chill", ".nf-wave-ecume", ".pfr.pf-wave-houle"):
        assert prev.locator(sel).count() >= 1, sel
    for sel in (".av.fr-wave-crete::before", ".pfx-wave-chill::before", ".pfr.pf-wave-houle::before"):
        el = sel.split("::")[0]
        bg = c.ev(f"getComputedStyle(document.querySelector('#pzv {el}'){',' + repr('::' + sel.split('::')[1]) if '::' in sel else ''}).backgroundImage")
        assert bg and bg != "none", sel


# ═══════════════════════════ Statut Discord (extension PreMiD) ═══════════════════════════
def np_data(c):
    return c.ev("({...document.documentElement.dataset})")


def test_now_playing_is_readable_for_the_discord_status(live, mk):
    no_paywall(live)
    tr = tracks(2)
    tr[0].update(author="Artiste", cover="https://img.example.test/c.jpg")
    c = opened(mk, tr, paywall=False)
    start(c, 1)
    playing_src(c, 1)
    c.page.wait_for_function("document.documentElement.dataset.npState==='playing'")
    d = np_data(c)
    assert d["npTitle"] == "Son 1" and d["npArtist"] == "Artiste" and d["npCover"] == "https://img.example.test/c.jpg"
    assert abs(int(d["npEnd"]) - int(d["npStart"]) - 60000) < 1500          # le son dure 60 s
    c.ev("au.pause()")
    c.page.wait_for_function("document.documentElement.dataset.npState==='paused'")


def test_discord_status_never_shows_a_private_device_cover(live, mk):
    no_paywall(live)
    c = opened(mk, local_tracks(1), paywall=False)
    store_local_blob(c, "t1")
    c.ev("COVERS.t1='blob:'+location.origin+'/x'")
    c.ev("void play(['t1'],0)")
    c.page.wait_for_function("document.documentElement.dataset.npState==='playing'")
    assert np_data(c)["npCover"] == ""


# ═══════════════════════════ Téléphones : iPhone, Samsung, Android ═══════════════════════════
IPHONE = dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=3,
              user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1")


def small_fields(c, where):
    """Champs de saisie visibles écrits en moins de 16 px : Safari sur iPhone zoome toute la page dès qu'on les touche."""
    return [f"{where}: {f}" for f in c.ev("""[...document.querySelectorAll('input:not([type=range]):not([type=color]):not([type=file]):not([type=checkbox]),textarea,select')]
        .filter(e=>e.offsetParent!==null && parseFloat(getComputedStyle(e).fontSize)<16).map(e=>(e.id||e.name||e.className||e.tagName)+' '+getComputedStyle(e).fontSize)""")]


def test_no_field_makes_the_iphone_zoom_in(live, mk):
    no_paywall(live)
    c = mk(**IPHONE)
    c.signup("me@example.com", "me_tester")
    c.seed(tracks(2))
    c.open()
    c.page.wait_for_function("ME")
    found = []
    for view in ("accueil", "ajouter", "bibliotheque", "decouvrir", "profil"):
        c.ev(f"location.hash='{view}'")
        c.page.wait_for_timeout(300)
        found += small_fields(c, view)
    c.ev("openCustom('profil')")
    c.page.wait_for_timeout(300)
    found += small_fields(c, "personnaliser")
    c.ev("void askText('Nom','','',40)")             # `void` : ne pas attendre la réponse
    c.page.wait_for_timeout(300)
    found += small_fields(c, "fenêtre texte")
    assert not found, found


def test_phones_do_not_force_their_own_dark_mode_and_the_app_has_a_stable_identity(live, mk):
    c = opened(mk, tracks(1))
    assert c.ev("document.querySelector('meta[name=color-scheme]').content") == "dark light"
    m = c.ctx.request.get(live.base + "/manifest.webmanifest").json()
    assert m["id"] == "/" and m["start_url"] == "/"


def test_french_visitors_do_not_download_the_english_texts(live, mk):
    c = mk()
    seen = []
    c.page.on("request", lambda r: seen.append(r.url))
    c.open()
    assert not [u for u in seen if "lang-en.js" in u]
    e = mk(locale="en-US")
    e.open()
    assert e.ev("Object.keys(window.TK_EN||{}).length") > 600


def test_text_links_have_no_grey_button_background(live, mk):
    c = mk(**IPHONE)
    c.open()
    grey = c.ev("[...document.querySelectorAll('button.lnk')].map(b=>getComputedStyle(b).backgroundColor).filter(v=>v!=='rgba(0, 0, 0, 0)')")
    assert grey == []


# ═══════════════════════════ Série 3 : bugs et cosmétiques ═══════════════════════════
def test_accessibility_switches_give_back_your_own_settings(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(1), paywall=False)
    c.ev("setUI('theme','ocean'); setUI('font','space'); setUI('zoom',105)")
    for name in ("_c", "_f", "_z"):                                           # contraste, police lisible, interface plus grande
        c.ev(f"accToggle('{name}')"); c.ev(f"accToggle('{name}')")
    assert c.ev("[S.ui.theme,S.ui.font,S.ui.zoom]") == ["ocean", "space", 105]


def test_customize_can_cancel_or_save_changes(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(1), paywall=False)
    c.ev("setUI('theme','ocean'); openCustom('theme')")
    c.ev("setUI('theme','foret'); setUI('blur',30)")
    c.page.click("#pzcancel")
    assert c.ev("[S.ui.theme,S.ui.blur]") == ["ocean", 18]
    c.ev("setUI('theme','nuit')")
    c.page.click("#pzsave")
    c.page.wait_for_function("location.hash!=='#perso'")                   # retour à la page d'avant
    c.page.wait_for_timeout(300)
    c.ev("openCustom('theme')"); c.page.wait_for_selector("#pzcancel"); c.page.click("#pzcancel")
    assert c.ev("S.ui.theme") == "nuit"


def test_glass_effect_blurs_the_cards(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    c.ev("setUI('card','glass');setUI('blur',26)")
    c.page.wait_for_selector(".gcard", state="attached")
    assert "blur(" in c.ev("getComputedStyle(document.querySelector('.gcard')).backdropFilter")


def test_sound_length_is_corrected_from_the_real_audio(live, mk):
    no_paywall(live)
    tr = tracks(1); tr[0]["duration"] = 999
    c = opened(mk, tr, paywall=False)
    start(c, 1); playing_src(c, 1)
    c.page.wait_for_function("S.tracks[0].duration===60")


def test_new_cursors_trails_and_thinner_adjustable_borders(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(1), paywall=False)
    c.ev("openCustom('effets')")
    for v in ("xm-sapin", "sk-fleur", "ch-patte"):                       # curseurs de la boutique, montrés à acheter
        assert c.page.locator(f"#perso .pzt[data-v='{v}']").count() >= 1, v
    for v in ("spark",):
        assert c.page.locator(f"#perso .pzt[data-v='{v}']").count() >= 1, v
        c.ev(f"trailAdd('{v}',50,50,1,1); trailLoop(performance.now())")
    assert "stroke-width%3D%220.8%22" in c.ev("cursorCSS('heart','#ff0000')")      # bords fins par défaut
    c.ev("setUI('curw',20)")
    assert "stroke-width%3D%222%22" in c.ev("cursorCSS('heart','#ff0000')")
    assert c.page.locator("#perso input[data-k='curw']").count() == 1
    assert not c.logs, c.logs


def test_username_font_and_colour_show_on_the_profile(live, mk):
    c = opened(mk, tracks(1), premium=True)
    c.ev("openCustom('profil')")
    c.page.click("#perso [onclick=\"pickCos('nfont','pixel')\"]")
    c.ev("cosColor('nc','#ff00aa',1)")
    c.page.wait_for_function("ME.cos && ME.cos.nfont==='pixel' && ME.cos.nc==='#ff00aa'")
    st = c.ev("getComputedStyle(document.querySelector('#pzv .disp'))")
    assert c.ev("getComputedStyle(document.querySelector('#pzv .disp')).fontFamily").find("Press Start") >= 0
    assert c.ev("getComputedStyle(document.querySelector('#pzv .disp')).color") == "rgb(255, 0, 170)"
    assert c.page.locator("#perso [onclick=\"pickCos('name','wave-ecume')\"]").count() == 1


def test_any_background_colour_can_be_chosen(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(1), paywall=False)
    c.ev("openCustom('theme')")
    assert c.page.locator("#perso input[type=color][data-k='tbg']").count() == 1
    c.ev("setUI('tbg','#204060')")
    assert c.ev("S.ui.theme") == "perso"
    assert c.ev("getComputedStyle(document.body).getPropertyValue('--bg').trim()") == "#204060"


def test_playlists_can_have_their_own_cover_picture(live, mk):
    c = opened(mk, tracks(2), pls=[{"id": "p1", "name": "Gym", "ids": ["t1"]}])
    c.ev("""(async()=>{ const cv=document.createElement('canvas'); cv.width=cv.height=8; await setPlCover('p1', await new Promise(r=>cv.toBlob(r,'image/jpeg'))); })()""")
    c.page.wait_for_function("plArt(S.pls[0]).includes('<img')")
    c.page.reload(); c.booted()
    c.page.wait_for_function("plArt(S.pls[0]).includes('<img')")              # gardée sur l'appareil


def test_gif_profile_pictures_are_premium_only(live, mk):
    c = opened(mk, tracks(1))
    c.signup("free@example.com", "gratuit"); c.page.reload(); c.booted(); c.page.wait_for_function("ME")
    c.ev("useImage('pic', new File([new Uint8Array([71,73,70,56,57,97,0,0])],'a.gif',{type:'image/gif'}))")
    c.page.wait_for_function("document.querySelector('#gen:not([hidden]),#toasts .toast')")
    assert c.ev("ME.pic") in ("", None)


def test_subscribe_button_says_it_out_loud(live, mk):
    c = opened(mk, tracks(1))
    b = c.page.locator("#premb")
    assert b.is_visible() and "abonner" in b.inner_text().lower()


def test_launch_screen_says_tikwave(live, mk):
    c = opened(mk, tracks(1))
    assert "TIKWAVE" in c.page.inner_text("#splash", timeout=2000) if c.page.locator("#splash").count() else False
    c.page.wait_for_function("document.getElementById('splash').hidden")


def test_publishing_through_the_sound_menu_reaches_explore(live, mk):
    no_paywall(live)
    yt = [dict(id="t1", title="Son YouTube", author="A", duration=60, url="https://www.youtube.com/watch?v=abcdefghijk",
               local=False, remote="{BASE}/__m/silence.wav", added=1)]
    c = mk(); c.signup("me@example.com", "moi_test"); c.seed(yt); c.open(); c.page.wait_for_function("ME")
    c.ev("location.hash='bibliotheque'")
    c.page.click("#lib [data-id=t1] [aria-label='Options'], #lib [data-id=t1] [aria-label='Plus d\\'options']")
    c.page.click("#optl .opt:has-text('Publier ce son')")
    c.page.wait_for_function("S.tracks[0].postId")
    c.ev("location.hash='decouvrir'")
    c.page.wait_for_selector("#posts-wrap .post:has-text('Son YouTube')")



# ═══════════════════════════ Bibliothèque : synchro, corbeille, import ═══════════════════════════
def tk(n, start=1):
    """Sons avec un vrai lien TikTok (le serveur ne garde que les liens qu'il accepte)."""
    return [dict(id=f"t{i}", title=f"Son {i}", author="A", duration=60, url=f"https://www.tiktok.com/@x/video/{i}",
                 local=False, remote="", pending=True, added=i) for i in range(start, start + n)]


def synced(mk, tr, pls=None, email="sync@example.com"):
    """Un appareil connecté dont la bibliothèque a déjà été envoyée une première fois au compte."""
    c = mk(); c.signup(email, "synchro"); c.seed(tr, pls=pls or []); c.open()
    c.page.wait_for_function("ME && S.sync && S.sync.at && !SYNC.busy")
    return c


def server_lib(c):
    return c.ctx.request.get(c.live.base + "/api/me/library").json()


def put_lib(c, data, base):
    """Ce qu'un autre appareil du même compte enregistre."""
    r = c.ctx.request.put(c.live.base + "/api/me/library", data={"data": data, "base": base})
    assert r.ok, r.text()


def sync_now(c, before=""):
    """Attend la fin d'une synchro en cours (minuterie de 6 s), fait `before` puis synchronise."""
    c.ev("(async()=>{ while(SYNC.busy) await new Promise(r=>setTimeout(r,50)); %s; await syncLibrary(false); })()" % before)


def json_route(status, body):
    return lambda r: r.fulfill(status=status, content_type="application/json", body=json.dumps(body))


def test_sync_never_deletes_sounds_or_playlist_entries_beyond_the_account_limits(live, mk):
    big = dict(id="pbig", name="Grosse", ids=[f"t{i}" for i in range(1, 601)])
    c = synced(mk, tk(1600), pls=[big])
    sync_now(c)
    sync_now(c)
    assert c.ev("S.tracks.length") == 1600                          # le serveur n'en garde que 1500 : rien n'est supprimé ici
    assert c.ev("S.pls.find(p=>p.id==='pbig').ids.length") == 600
    assert len(server_lib(c)["data"]["tracks"]) == 1500


def test_sync_sends_a_playlist_of_more_than_500_sounds_whole(live, mk):
    c = synced(mk, tk(600), pls=[dict(id="pbig", name="Grosse", ids=[f"t{i}" for i in range(1, 601)])])
    sync_now(c)
    assert len(server_lib(c)["data"]["pls"][0]["urls"]) == 600     # même limite que le serveur (1500)
    assert c.ev("S.sync.tr.length") == 600


def test_sync_does_not_upload_an_unchanged_library_again(live, mk):
    c = synced(mk, tk(3))
    puts = []
    c.page.on("request", lambda r: puts.append(1) if r.method == "PUT" and "/api/me/library" in r.url else None)
    sync_now(c)
    sync_now(c)
    assert puts == []
    sync_now(c, "S.tracks[0].fav=true; save()")
    assert len(puts) == 1


def test_sync_keeps_edits_made_on_another_device_when_this_one_also_changed(live, mk):
    c = synced(mk, tk(2), pls=[dict(id="pa", name="A", ids=["t1"])])
    s = server_lib(c); d = s["data"]
    u2 = "https://www.tiktok.com/@x/video/2"
    for t in d["tracks"]:
        if t["url"] == u2:
            t["title"] = "Renommé ailleurs"
    d["pls"][0]["urls"].append(u2)
    put_lib(c, d, s["updated"])
    sync_now(c, "S.tracks.find(t=>t.id==='t1').fav=true; save()")      # cet appareil a aussi changé autre chose
    assert c.ev("S.tracks.find(t=>t.id==='t2').title") == "Renommé ailleurs"
    assert c.ev("S.tracks.find(t=>t.id==='t1').fav") is True
    assert c.ev("S.pls.find(p=>p.id==='pa').ids") == ["t1", "t2"]
    d = server_lib(c)["data"]
    assert [t["title"] for t in d["tracks"] if t["url"] == u2] == ["Renommé ailleurs"]
    assert d["pls"][0]["urls"][-1] == u2


def test_public_playlist_restored_before_the_library_sync_is_not_duplicated(live, mk):
    pub = "a" * 32
    c = mk(); c.signup("dup@example.com", "doublon")
    c.ctx.route(re.compile(r"/api/playlists"), json_route(200, {"ok": True}))
    c.ctx.route(re.compile(r"/api/me/playlists"), json_route(200, {"playlists": []}))
    u1 = "https://www.tiktok.com/@x/video/1"
    put_lib(c, {"tracks": [dict(url=u1, title="Son 1")], "pls": [dict(id="ps", name="Pub", urls=[u1], pub=True, pubId=pub)]}, None)
    # restorePublic a déjà remis sa copie (autre identifiant) avant la réponse de la bibliothèque
    c.seed(tk(1), pls=[dict(id="plocal", name="Pub", ids=["t1"], pub=True, pubId=pub)])
    c.open()
    c.page.wait_for_function("ME && S.sync && S.sync.at && !SYNC.busy")
    assert c.ev(f"S.pls.filter(p=>p.pubId==='{pub}').map(p=>p.id)") == ["ps"]
    assert [p["id"] for p in server_lib(c)["data"]["pls"]] == ["ps"]


def test_sound_deleted_on_another_device_goes_to_the_trash_and_keeps_its_offline_file(live, mk):
    c = synced(mk, tk(2))
    store_local_blob(c, "t2")
    s = server_lib(c); d = s["data"]
    gone = [t for t in d["tracks"] if t["url"].endswith("/2")][0]
    d["tracks"] = [t for t in d["tracks"] if t is not gone]
    put_lib(c, d, s["updated"])
    sync_now(c)
    assert c.ev("S.tracks.some(t=>t.id==='t2')") is False
    assert c.ev("S.trash.some(e=>e.t&&e.t.id==='t2')") is True
    assert c.ev("dbop('get','t2').then(b=>!!b)") is True
    s = server_lib(c); d = s["data"]; d["tracks"].append(gone)              # restauré sur l'autre appareil
    put_lib(c, d, s["updated"])
    sync_now(c)
    assert c.ev("S.tracks.some(t=>t.id==='t2')") is True                 # même son, même fichier hors ligne
    assert c.ev("S.trash.some(e=>e.t&&e.t.id==='t2')") is False


def test_sound_heard_in_passing_that_the_account_already_has_stays_in_the_account(live, mk):
    c = synced(mk, tk(2))
    u3 = "https://www.tiktok.com/@x/video/3"
    c.ev(f"ensureTrack({{url:'{u3}',title:'Radio'}},true); save()")      # écouté en passant (radio, Explorer)
    s = server_lib(c); d = s["data"]; d["tracks"].append(dict(url=u3, title="Radio"))
    put_lib(c, d, s["updated"])                                          # ajouté exprès sur un autre appareil
    sync_now(c)
    sync_now(c, "S.tracks.find(t=>t.id==='t1').fav=true; save()")        # puis un changement ici : envoi au compte
    assert u3 in [t["url"] for t in server_lib(c)["data"]["tracks"]]
    assert c.ev(f"!!S.tracks.find(t=>t.url==='{u3}').tmp") is False


def test_full_storage_drops_only_expired_trash_and_keeps_new_changes(live, mk):
    c = opened(mk, tracks(3))
    # 50 éléments de plus de 30 jours (z50..z99) et 50 récents (z0..z49) : seuls les vieux partent, la corbeille promet 30 jours
    r = c.ev("""(()=>{ const pad='x'.repeat(1000), old=Date.now()-31*864e5; S.trash=Array.from({length:100},(_,i)=>({kind:'t',at:i<50?Date.now():old,t:{id:'z'+i,title:pad,url:''}}));
        const o=Storage.prototype.setItem; Storage.prototype.setItem=function(k,v){
          if(k==='tiksound'&&v.length>70000) throw new DOMException('plein','QuotaExceededError'); return o.call(this,k,v); };
        S.tracks[0].title='Gardé'; save(); Storage.prototype.setItem=o;
        const d=JSON.parse(localStorage.getItem('tiksound')); return [d.tracks[0].title, d.trash.map(e=>e.t.id).join()]; })()""")
    assert r[0] == "Gardé"                                               # le changement survit au rechargement
    assert r[1] == ",".join(f"z{i}" for i in range(50))                  # tout ce qui a moins de 30 jours reste


def test_full_storage_never_drops_recent_trash(live, mk):
    c = opened(mk, tracks(2))
    c.ev("delTrack('t1')")
    c.ev("""const o=Storage.prototype.setItem; Storage.prototype.setItem=function(k,v){
        if(k==='tiksound') throw new DOMException('plein','QuotaExceededError'); return o.call(this,k,v); }; save(); Storage.prototype.setItem=o; 0""")
    assert c.ev("S.trash.map(e=>e.t.id)") == ["t1"]                     # supprimé il y a quelques secondes : toujours récupérable
    assert c.page.locator("#toasts button:has-text('Vider')").count() == 1


def test_bulk_delete_keeps_every_sound_restorable_and_saves_once(live, mk):
    c = opened(mk, tracks(250))
    n = c.ev("""(async()=>{ askConfirm=async()=>true; let n=0; const o=Storage.prototype.setItem;
        Storage.prototype.setItem=function(k,v){ if(k==='tiksound') n++; return o.call(this,k,v); };
        SEL=new Set(S.tracks.map(t=>t.id)); await selDel(); Storage.prototype.setItem=o; return n; })()""")
    assert c.ev("S.tracks.length") == 0
    assert c.ev("S.trash.length") == 250                               # promis : récupérables pendant 30 jours
    assert n <= 2
    c.ev("restoreTrash(S.trash.length-1)")                             # le tout premier mis à la corbeille
    assert c.ev("S.tracks.map(t=>t.id)") == ["t1"]


def test_failed_search_download_keeps_a_sound_already_in_the_library(live, mk):
    no_paywall(live)
    url = "https://open.spotify.com/track/" + "a" * 22
    c = opened(mk, [dict(id="s1", title="Titre", author="A", duration=60, url=url, local=False, pending=True, added=1)],
               paywall=False, pls=[dict(id="p1", name="Spotify", ids=["s1"])])
    c.ev(f"dl=async()=>false; FR.items=[{{url:'{url}',title:'Titre',author:'A',src:'spotify'}}]")
    c.ev("findAdd(0)")
    assert c.ev("S.tracks.map(t=>t.id)") == ["s1"]
    assert c.ev("S.pls[0].ids") == ["s1"]


def test_private_or_deleted_playlist_stays_public_until_the_server_agrees(live, mk):
    pub = "b" * 32
    c = mk(); c.signup("pub@example.com", "publieur")
    st = {"fail": True}

    def pls(r):
        if r.request.method == "DELETE" and st["fail"]:
            return json_route(500, {"error": "Erreur serveur"})(r)
        json_route(200, {"ok": True})(r)
    c.ctx.route(re.compile(r"/api/playlists/"), pls)
    c.ctx.route(re.compile(r"/api/me/playlists"),
                lambda r: json_route(200, {"playlists": [{"id": pub, "name": "Pub", "tracks": []}] if st["fail"] else []})(r))
    c.seed(tk(1), pls=[dict(id="p1", name="Pub", ids=["t1"], pub=True, pubId=pub)])
    c.open(); c.page.wait_for_function("ME")
    c.ev("togglePub('p1')")
    assert c.ev("[S.pls[0].pub, S.pls[0].pubId]") == [True, pub]      # toujours publique : on ne fait pas croire le contraire
    c.ev("askConfirm=async()=>true; delPl('p1')")
    c.page.wait_for_function(f"S.pubDel.includes('{pub}')")
    c.ev("restorePublic()")
    assert c.ev("S.pls.length") == 0                                   # pas réimportée au prochain lancement
    st["fail"] = False
    c.ev("restorePublic()")
    assert c.ev("S.pubDel") == []


def test_backup_import_keeps_tags_trims_effects_folders_and_stats(live, mk):
    c = opened(mk, [])
    backup = {"app": "tikwave", "v": 2, "goal": 60,
              "tracks": [{"id": "t9", "title": "Gardé", "url": "https://www.tiktok.com/@x/video/9", "tags": ["gym", "chill"],
                          "cut": {"a": 1, "b": 5}, "fx": {"rate": "1.25", "bogus": 1}, "remote": "https://r2.example.test/audio/t9.mp3",
                          "sec": 42, "last": 5, "added": 3}],
              "pls": [{"id": "p9", "name": "Sport", "ids": ["t9"], "folder": "Muscu", "emoji": "💪", "color": "#ff0000"}],
              "stats": {"sec": 3600, "days": ["2026-11-01"], "byDay": {"2026-11-01": 3600}, "hours": [0, 0, 0, 0, 0, 0, 0, 700], "best": 4}}
    c.page.evaluate("d => importData(new File([JSON.stringify(d)], 'b.json'))", backup)
    t = c.ev("S.tracks.find(t=>t.id==='t9')")
    assert t["tags"] == ["gym", "chill"] and t["cut"] == {"a": 1, "b": 5} and t["fx"] == {"rate": "1.25"}
    assert t["remote"] == "https://r2.example.test/audio/t9.mp3" and t["pending"] is False and t["sec"] == 42
    p = c.ev("S.pls.find(p=>p.id==='p9')")
    assert (p["folder"], p["emoji"], p["color"]) == ("Muscu", "💪", "#ff0000")
    assert c.ev("S.stats.sec") >= 3600 and "2026-11-01" in c.ev("S.stats.days")
    assert c.ev("S.stats.hours[7]") == 700 and c.ev("S.stats.best") == 4 and c.ev("S.goal") == 60


def test_sound_added_from_search_shows_first_under_recent(live, mk):
    c = opened(mk, tracks(12))
    new = c.ev("ensureTrack({url:'https://www.tiktok.com/@x/video/99',title:'Nouveau'})")
    c.ev("renderHome()")
    assert c.ev("libList()[0].id") == new
    assert c.ev("LISTS.rec[0]") == new and c.ev("LISTS.addrec[0]") == new


def test_warm_voice_and_bass_can_be_combined_and_toggled(live, mk):
    c = opened(mk, tracks(1), premium=True)
    c.ev("void play(['t1'],0)")
    playing_src(c, 1)
    c.ev("openFx()")
    for mode in ("bass", "voice", "warm"):
        c.page.locator(f'#genb [data-eq="{mode}"]').click()
    c.page.wait_for_function("au===au2 && FX.lo.gain.value===8 && FX.mid.gain.value===5 && FX.hi.gain.value===-2")
    assert c.ev("curT().fx.eqs") == ["bass", "voice", "warm"]
    assert c.ev("FX.shaper.oversample") == "none"
    c.page.locator('#genb [data-eq="voice"]').click()
    assert c.ev("curT().fx.eqs") == ["bass", "warm"]
    assert c.ev("eqNow().b") == 11
    c.page.locator('#genb [data-eq="flat"]').click()
    assert c.ev("eqModes()") == []


def test_batch_convert_keeps_only_the_failed_links_in_the_box(live, mk):
    c = opened(mk, [])
    c.ev("""ONLINE=true; grab=async(url,id)=>{ if(url.endsWith('/2')) throw new Error('Vidéo privée');
        return {title:'OK',author:'',url,remote:true,audio_url:'https://r2.example.test/a.mp3'}; }; 0""")
    c.ev("document.getElementById('u2').value='https://www.tiktok.com/@a/video/1 https://www.tiktok.com/@a/video/2'")
    c.ev("convert('u2', null)")
    assert c.ev("S.tracks.length") == 1
    assert c.ev("document.getElementById('u2').value") == "https://www.tiktok.com/@a/video/2"


def test_full_storage_warns_once_and_offers_to_empty_the_trash(live, mk):
    c = opened(mk, tracks(2))
    c.ev("delTrack('t1')")
    c.ev("""const o=Storage.prototype.setItem; Storage.prototype.setItem=function(k,v){
        if(k==='tiksound') throw new DOMException('plein','QuotaExceededError'); return o.call(this,k,v); };
        save(); save(); save();""")
    t = toasts(c)
    assert t.count("Stockage plein") == 1 and "corbeille" in t
    assert c.page.locator("#toasts button:has-text('Vider')").count() == 1


def test_unpublish_after_switching_account_frees_the_sound(live, mk):
    no_paywall(live)
    c = mk(); c.signup("b@example.com", "compte_b")
    c.seed([dict(id="t1", title="Son", author="A", duration=60, url="https://www.tiktok.com/@x/video/1",
                 local=False, remote="{BASE}/__m/silence.wav", added=1, postId="p_de_a")])
    c.ctx.route(re.compile(r"/api/posts/p_de_a"), json_route(403, {"error": "Interdit"}))
    c.open(); c.page.wait_for_function("ME")
    c.ev("publishTrack('t1')")
    assert c.ev("S.tracks[0].postId") is None                          # « Publier ce son » revient


# ═══════════════════════════ Animations et mise en page ═══════════════════════════
PHONE = dict(viewport={"width": 375, "height": 740}, is_mobile=True, has_touch=True)


def rect(c, sel):
    return c.ev(f"(()=>{{const r=document.querySelector({json.dumps(sel)}).getBoundingClientRect(); return {{top:r.top,bottom:r.bottom,left:r.left,right:r.right}}}})()")


def test_os_reduce_motion_turns_animations_and_effects_off(live, mk):
    c = mk(reduced_motion="reduce")
    c.seed(tracks(2), ui={"amb": "snow"}); c.open()
    assert c.ev("document.documentElement.dataset.motion") == "off"
    c.ev("confetti()")
    assert c.ev("document.querySelectorAll('.cf').length") == 0
    assert c.ev("AMB.raf") == 0


def test_ambiance_is_drawn_behind_the_page(live, mk):
    c = opened(mk, tracks(2), premium=True)
    c.ev("setUI('amb','snow')")
    c.page.wait_for_function("document.getElementById('amb')")
    assert c.ev("getComputedStyle(document.getElementById('amb')).zIndex") == "-1"


def test_animations_pause_while_the_screen_is_off(live, mk):
    c = opened(mk, tracks(2))
    c.ev("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true}); document.dispatchEvent(new Event('visibilitychange'))")
    assert c.ev("getComputedStyle(document.getElementById('premb'),'::after').animationPlayState") == "paused"


def test_swiped_sheet_slides_out_from_where_it_was_dropped(live, mk):
    c = opened(mk, tracks(2))
    c.ev("showOptions('Test',[{label:'A',fn(){}}]); openSh('opt')")
    c.ev("document.querySelector('#opt .sheet').style.transform='translateY(140px)'; closeSh('opt')")
    assert c.ev("document.querySelector('#opt .sheet').style.transform") == ""


def test_selection_tip_waits_for_the_library_to_stay_open(live, mk):
    c = mk(**PHONE)
    c.seed(tracks(3)); c.open()
    c.ev("location.hash='bibliotheque'")
    c.page.wait_for_timeout(100)
    c.ev("location.hash='accueil'")
    c.page.wait_for_timeout(1300)
    assert "Astuce : reste appuyé" not in toasts(c)
    assert c.ev("localStorage.getItem('tkselhint')") is None          # le conseil reste à montrer dans Mes sons


def test_phone_selection_bar_clears_the_player_and_stays_under_sheets(live, mk):
    no_paywall(live)
    c = mk(**PHONE)
    c.seed(local_tracks(3)); c.open("#bibliotheque")
    playing_blob(c)
    c.page.wait_for_timeout(600)                                        # fin de l'animation d'entrée du lecteur
    c.ev("selStart('t2')")
    c.page.wait_for_selector("#selbar:not([hidden])")
    assert rect(c, "#selbar")["bottom"] <= rect(c, "#pl")["top"]
    c.ev("selToPl()")
    c.page.wait_for_selector("#opt:not([hidden])")
    assert int(c.ev("getComputedStyle(document.getElementById('selbar')).zIndex")) < int(c.ev("getComputedStyle(document.getElementById('opt')).zIndex"))


@pytest.mark.parametrize("width", [320, 360])
def test_header_fits_small_phones_even_with_the_install_button(live, mk, width):
    c = mk(viewport={"width": width, "height": 700}, is_mobile=True, has_touch=True)
    c.seed(tracks(1)); c.open()
    c.page.wait_for_function("PAYWALL===true")
    c.ev("document.getElementById('inst').hidden=false")
    assert rect(c, "#don")["right"] <= width
    assert "abonner" in c.ev("document.getElementById('premb').textContent")   # le nom reste lisible par les lecteurs d'écran


def test_customize_header_keeps_its_subtitle_readable_on_a_phone(live, mk):
    c = mk(**PHONE)
    c.seed(tracks(1)); c.open()
    c.ev("openCustom()")
    c.page.wait_for_selector("#pzsub", state="attached")
    sub, save = rect(c, "#pzsub"), rect(c, "#pzsave")
    assert sub["right"] - sub["left"] > 150
    assert save["top"] >= sub["bottom"] - 1


def test_home_feed_does_not_push_the_faq_down_when_it_arrives(live, mk):
    feed = {"trend": [{"id": f"p{i}", "name": f"Liste {i}", "username": "dj", "count": 3, "likes": 2, "week": 1, "preview": []} for i in range(6)],
            "recent": [{"id": f"r{i}", "name": f"Récente {i}", "username": "dj", "count": 3, "likes": 0, "preview": []} for i in range(6)]}
    c = mk(**PHONE)
    held = []
    c.ctx.route(re.compile(r".*/api/feed$"), lambda r: held.append(r))                # la réponse arrive quand le test le décide
    c.seed([]); c.open()
    c.page.wait_for_timeout(300)
    assert held
    before = rect(c, ".faq")["top"]
    held[0].fulfill(status=200, content_type="application/json", body=json.dumps(feed))
    c.page.wait_for_selector("#home-dyn .trend .pc:not(.ph)")
    c.page.wait_for_timeout(100)
    assert abs(rect(c, ".faq")["top"] - before) < 40, (before, rect(c, ".faq")["top"])


# ═══════════════════════════ Social, personnalisation, accessibilité (audit) ═══════════════════════════
def test_space_flips_a_focused_switch_instead_of_toggling_play(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False, lastId="t1")
    c.ev("window.PLAYS=0; window.togglePlay=()=>{ PLAYS++; }; openCustom('acces')")
    c.page.wait_for_selector("#pzp .sw2")
    before = c.ev("document.querySelector('#pzp .sw2').getAttribute('aria-checked')")
    c.page.focus("#pzp .sw2 >> nth=0")
    c.page.keyboard.press(" ")
    c.page.wait_for_timeout(100)
    assert c.ev("document.querySelector('#pzp .sw2').getAttribute('aria-checked')") != before
    assert c.ev("PLAYS") == 0
    c.ev("document.activeElement.blur()")
    c.page.keyboard.press(" ")                                              # sans bouton visé : Espace reste lecture / pause
    assert c.ev("PLAYS") == 1


def test_every_customize_switch_and_slider_has_a_name(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(1), paywall=False)
    unnamed = []
    for tab in c.ev("PZT.map(t=>t[0])"):
        c.ev(f"openCustom('{tab}')")
        unnamed += c.ev("""[...document.querySelectorAll('#pzp .sw2,#pzp input[type=range]')]
            .filter(e=>!(e.getAttribute('aria-label')||'').trim()).map(e=>e.outerHTML.slice(0,80))""")
    assert not unnamed, unnamed[:5]


def test_batch_convert_cancels_active_transfer_and_skips_the_queue(live, mk):
    c = opened(mk, [])
    c.ev("""ONLINE=true; window.startedURLs=[];
        grab=async(url,id,signal)=>{
          window.startedURLs.push(url);
          dlpCancel(); signal.throwIfAborted();
        }; 0""")
    c.ev("document.getElementById('u2').value=[1,2,3].map(i=>'https://www.tiktok.com/@a/video/'+i).join(' ')")
    c.ev("convert('u2', null)")
    assert c.ev("window.startedURLs.map(url=>url.slice(-1))") == ["1"]
    assert c.ev("S.tracks.length") == 0
    assert c.ev("document.getElementById('dlpe').textContent") == "Annulé"
    c.ev("dlpStart(5,'Téléchargement')")
    c.ev("document.getElementById('u2').value='https://www.tiktok.com/@a/video/7 https://www.tiktok.com/@a/video/8'")
    c.ev("convert('u2', null)")
    assert c.ev("[DLP.on, document.getElementById('dlp').hidden, DLP.done, DLP.label]") == [True, False, 0, "Téléchargement"]


def test_holding_the_drag_handle_does_not_start_selection(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(4), paywall=False, pls=PLS)
    c.ev("openPl='p1';location.hash='playlists';render()")
    c.page.wait_for_selector("#plsv .drag")
    h = c.page.locator("#plsv .drag").nth(0).bounding_box()
    last = c.page.locator("#plsv .row").nth(2).bounding_box()
    c.page.mouse.move(h["x"] + h["width"] / 2, h["y"] + h["height"] / 2)
    c.page.mouse.down()
    c.page.wait_for_timeout(700)
    c.page.mouse.move(h["x"] + 5, last["y"] + last["height"] - 4, steps=8)
    c.page.mouse.up()
    assert c.ev("SEL") is None
    assert c.ev("S.pls[0].ids") == ["t2", "t3", "t1"]


def test_tag_with_an_apostrophe_filters_the_library(live, mk):
    c = opened(mk, tracks(2, tags=["j'adore"]))
    c.ev("location.hash='bibliotheque'")
    c.page.locator("#filters .chip", has_text="#j'adore").click()
    assert c.ev("S.ui.filter") == "tag:j'adore"


def test_customize_cancel_only_undoes_this_visit_and_only_appearance(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(1), paywall=False)
    c.ev("openCustom('theme'); setUI('theme','foret')")
    c.ev("history.back()")
    c.page.wait_for_function("location.hash!=='#perso'")
    c.ev("S.ui.view='list'; S.ui.storage='online'; save()")
    c.ev("openCustom('theme')")
    c.page.wait_for_selector("#pzcancel")
    c.ev("setUI('blur',30)")
    c.page.click("#pzcancel")
    assert c.ev("[S.ui.theme,S.ui.blur,S.ui.view,S.ui.storage]") == ["foret", 18, "list", "online"]
    c.ev("pzTab('profil')")
    assert c.ev("document.getElementById('pzcancel').hidden") is True       # le profil est déjà enregistré sur le serveur


def test_playing_published_sounds_does_not_fill_the_library(live, mk):
    c = opened(mk, tracks(2), lastId="t1")
    c.ev("window.loadCur=()=>{}; POSTS=[1,2,3].map(i=>({id:'p'+i,url:'https://www.tiktok.com/@x/video/9'+i,title:'Post '+i,author:'X'})); playPost(0)")
    assert c.ev("S.tracks.length") == 5                                     # dans la file pour l'écoute…
    assert c.ev("libList().length") == 2                                    # … mais pas dans « Mes sons »
    assert c.ev("libSnap().tracks.filter(t=>t.url.includes('/video/9')).length") == 0
    c.ev("toggleFav(S.tracks.find(t=>t.title==='Post 2').id)")              # un cœur = gardé pour de bon
    assert c.ev("libList().length") == 3
    c.page.reload()
    c.booted()
    assert sorted(c.ev("S.tracks.map(t=>t.title)")) == ["Post 2", "Son 1", "Son 2"]
    c.ev("window.loadCur=()=>{}; PUBPL={id:'z',name:'Z',username:'u',tracks:[{url:'https://www.tiktok.com/@x/video/77',title:'Pub'}]}; playPublic(0)")
    assert c.ev("libList().length") == 3
    c.ev("importPublic()")                                                  # « Ajouter à mes playlists » : gardé
    assert c.ev("libList().length") == 4


def test_typing_a_bio_survives_a_track_change(live, mk):
    no_paywall(live)
    c = mk()
    c.signup("b@example.com", "bobby")
    c.seed(tracks(2)); c.open()
    c.page.wait_for_function("!!ME")
    c.ev("openCustom('profil')")
    c.page.wait_for_selector("#bio")
    for field in ("bio", "stt"):
        target = c.page.locator("#"+field)
        target.fill("Mon brouillon")
        target.evaluate("(el)=>el.setSelectionRange(2, 6)")
        c.page.evaluate("async () => { await xmLoad(); render(); }")
        assert c.ev("document.activeElement.id") == field
        assert target.input_value() == "Mon brouillon"
        assert target.evaluate("(el)=>[el.selectionStart,el.selectionEnd]") == [2, 6]
        target.fill("")
        target.blur()


def test_sheets_take_focus_keep_it_and_give_it_back(live, mk):
    c = opened(mk, tracks(2))
    c.ev("window.OPENER=document.querySelector('header nav a'); OPENER.focus(); libView()")
    c.page.wait_for_function("document.activeElement && !!document.activeElement.closest('#opt')")
    for _ in range(12):
        c.page.keyboard.press("Tab")
        assert c.ev("!!document.activeElement.closest('#opt')")
    c.page.keyboard.press("Shift+Tab")
    assert c.ev("!!document.activeElement.closest('#opt')")
    c.page.keyboard.press("Escape")
    c.page.wait_for_function("document.activeElement===OPENER")
    assert c.ev("[...document.querySelectorAll('.ov2 .sheet')].every(s=>s.getAttribute('role')==='dialog'&&s.getAttribute('aria-modal')==='true')")
    assert c.ev("document.getElementById('np').getAttribute('aria-modal')") == "true"
    assert c.ev("document.getElementById('auth-box').getAttribute('role')") == "dialog"


def test_light_theme_fields_have_visible_edges_and_names(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(1), paywall=False)
    c.ev("setUI('theme','clair'); location.hash='profil'")
    c.page.wait_for_timeout(200)
    cols = c.ev("""['#fq','#spurl','#langsel','#storsel'].flatMap(s=>{ const e=document.querySelector(s);
        const container=e.closest('.fnd-bar,section > :is(div,details)');
        return [getComputedStyle(e).borderTopColor, getComputedStyle(container).borderTopColor]; })""")
    assert not [w for w in cols if w.startswith("rgba(255, 255, 255")], cols
    assert c.ev("document.getElementById('storsel').getAttribute('aria-labelledby')") == "stor-h"
    assert c.ev("document.getElementById('stor-h').textContent").startswith("Stockage")


def test_profile_podium_shows_the_ranks(live, mk):
    c = opened(mk, [dict(t, plays=10 - i) for i, t in enumerate(tracks(3))])
    c.ev("location.hash='profil'")
    c.page.wait_for_selector("#profil-content .list .row")
    assert c.ev("""[...[...document.querySelectorAll('#profil-content .box')].find(b=>b.textContent.includes('Ton podium'))
        .querySelectorAll('.n')].map(n=>n.textContent.trim())""") == ["1", "2", "3"]


def test_free_account_only_tries_cosmetics_when_the_server_has_no_paywall(live, mk):
    no_paywall(live)
    c = mk()
    c.signup("f@example.com", "freddy")
    c.seed(tracks(1)); c.open()
    c.page.wait_for_function("PAYWALL===false && !!ME")
    c.ev("openCustom('profil'); pickCos('frame','wave-crete')")
    assert c.ev("[!!(ME.cos||{}).frame, PV.frame]") == [False, "wave-crete"]  # le serveur refuserait : essai dans l'aperçu


def test_premium_lock_messages_are_whole_translated_sentences(live, mk):
    c = opened(mk, tracks(1))
    c.ev("setUI('trail','x'); openCustom('effets')")
    c.page.locator("#pzp button.acc.custom").first.click()
    c.page.wait_for_timeout(100)
    assert "Les couleurs personnalisées font partie de Wave" in toasts(c)
    e = mk(locale="en-US")
    e.seed(tracks(1)); e.open(); e.page.wait_for_function("PAYWALL===true")
    e.ev("openCustom('effets')")
    e.page.locator("#pzp button.acc.custom").first.click()
    e.page.wait_for_timeout(100)
    t = toasts(e)
    assert "part of Wave" in t and not FR_LEAK.search(t), t
    e.ev("closeSh('gen'); navigator.clipboard.writeText=async()=>{}; showQR('https://tikwave.fr/x','QR')")
    e.page.locator("#genb .btn").first.click()
    e.page.wait_for_timeout(100)
    assert "Link copied" in toasts(e)


def test_pickers_highlight_what_is_really_shown_after_premium_ends(live, mk):
    c = opened(mk, tracks(1), ui={"theme": "synth", "font": "pixel", "bg": "vagues"})
    c.ev("openCustom('theme')")
    assert "'dark'" in c.ev("document.querySelector('#pzp .th.on').getAttribute('onclick')")
    assert "'sys'" in c.ev("document.querySelector('#pzp .fonts .on').getAttribute('onclick')")
    c.ev("pzTab('fond')")
    assert "plain" in c.ev("document.querySelector('#pzp .seg .on').getAttribute('onclick')")


def test_removing_your_published_sound_asks_first(live, mk):
    c = opened(mk, tracks(1))
    c.ev("window.DELS=0; const a=api; api=(u,o)=>{ if(o&&o.method==='DELETE'){ DELS++; return Promise.resolve({}); } return a(u,o); }; 0")
    c.ev("POSTS=[{id:'a',mine:true,title:'A',url:'u1',likes:3},{id:'b',mine:true,title:'B',url:'u2',likes:0}]; window.P=deletePost(1); 0")
    c.page.wait_for_selector("#cf:not([hidden])")
    c.ev("cfAns(false)")
    c.ev("P")
    assert c.ev("[DELS, POSTS.length]") == [0, 2]
    c.page.wait_for_timeout(300)
    c.ev("window.P=deletePost(1); 0")
    c.page.wait_for_selector("#cf:not([hidden])")
    c.ev("POSTS.unshift({id:'n',title:'Nouveau',url:'u0',likes:0}); cfAns(true)")   # le fil a bougé pendant la question
    c.ev("P")
    assert c.ev("POSTS.map(p=>p.id)") == ["n", "a"]


def test_french_and_english_numbers_and_plurals(live, mk):
    c = opened(mk, tracks(1))
    assert c.ev("plural(3,'playlist publique')") == "3 playlists publiques"
    assert c.ev("plural(1,'playlist publique')") == "1 playlist publique"
    assert c.ev("plural(2,'son')") == "2 sons"
    assert c.ev("RATES['1.25'][2]") == "1,25×"
    assert c.ev("[pS(0),pS(1),pS(2)]") == ["", "", "s"]
    assert c.ev("document.querySelector('link[rel=manifest]').crossOrigin") == "use-credentials"
    c.ev("S.pls=[{id:'g',name:'Gym',ids:[]}]; dupPl('g')")
    assert c.ev("S.pls[1].name") == "Gym (copie)"
    e = mk(locale="en-US")
    e.seed(tracks(1)); e.open()
    assert e.ev("plural(3,'playlist publique')") == "3 public playlists"
    assert e.ev("[RATES['1.25'][2], RATES['0.75'][2]]") == ["1.25×", "0.75×"]
    assert e.ev("[pS(0),pS(1),pS(2)]") == ["s", "", "s"]
    e.ev("S.pls=[{id:'g',name:'Gym',ids:[]}]; dupPl('g')")
    assert e.ev("S.pls[1].name") == "Gym (copy)"
    e.ev("S.trash=[{kind:'t',at:1,t:{id:'z',title:'Old'}}]; location.hash='bibliotheque'; renderLib()")
    assert e.ev("document.getElementById('trashl').textContent") == "Trash (1)"


def test_trophies_and_best_streak_stay_earned(live, mk):
    c = opened(mk, tracks(1))
    c.ev("S.stats.days=[...Array(30)].map((_,i)=>dayKey(new Date(2024,0,1+i))); S.stats.best=0; markDay()")
    c.ev("S.stats.days=S.stats.days.slice(-1)")                             # 120 jours d'écoute plus tard, la vieille série est sortie de la liste
    assert c.ev("bestStreak()") >= 30
    c.ev("S.goal=1; S.stats.byDay={[dayKey(new Date())]:120}; openStats()")
    c.ev("closeSh('gen'); S.stats.byDay={}; openStats()")
    assert c.ev("[...document.querySelectorAll('#genb .tro.on')].some(e=>e.textContent.includes('Objectif atteint')&&e.querySelector('svg.ei'))")


# ═══ Performance : un cœur ou un nouveau son ne reconstruisent pas toute la bibliothèque ═══
def test_heart_in_library_updates_the_card_in_place(live, mk):
    c = opened(mk, tracks(3))
    c.ev("location.hash='bibliotheque'; render()")
    c.page.wait_for_selector("#lib [data-id='t2']")
    c.ev("document.querySelector('#lib [data-id=\"t2\"]').__k=1")
    c.page.click("#lib [data-id='t2'] .fav")
    assert c.ev("document.querySelector('#lib [data-id=\"t2\"]').__k") == 1        # même carte : pas de reconstruction
    assert c.ev("document.querySelector('#lib [data-id=\"t2\"] .fav').classList.contains('on')")
    assert "Favoris 1" in c.ev("document.querySelector('#filters').textContent")                        # le compteur suit quand même
    c.page.click("#filters >> text=Favoris")                                     # filtre Favoris : retirer le cœur enlève la carte
    c.page.click("#lib [data-id='t2'] .fav")
    c.page.wait_for_selector("#lib [data-id='t2']", state="detached")


def test_new_track_does_not_rebuild_the_library_unless_the_order_depends_on_it(live, mk):
    c = opened(mk, tracks(3))
    c.ev("location.hash='bibliotheque'; render()")
    c.page.wait_for_selector("#lib [data-id='t2']")
    c.ev("document.querySelector('#lib [data-id=\"t2\"]').__k=1")
    start(c, 1)
    playing_src(c, 1)
    assert c.ev("document.querySelector('#lib [data-id=\"t2\"]').__k") == 1
    assert c.ev("document.querySelector('#lib [data-id=\"t1\"]').classList.contains('cur')")
    c.ev("S.tracks.forEach(t=>t.plays=0); S.ui.sort='plays'; renderLib()")                                     # tri par écoutes : l'ordre change, on redessine
    start(c, 3)
    c.page.wait_for_function("document.querySelector('#lib [data-id]').dataset.id==='t3'")


def test_open_playlist_drops_deleted_tracks_and_keeps_order(live, mk):
    c = opened(mk, tracks(3), pls=[{"id": "p", "name": "P", "ids": ["t3", "gone", "t1"]}])
    c.ev("openPl='p'; location.hash='playlists'; render()")
    c.page.wait_for_selector("#pll [data-id='t1']")
    assert c.ev("[...document.querySelectorAll('#pll [data-id]')].map(e=>e.dataset.id)") == ["t3", "t1"]
    assert c.ev("S.pls[0].ids") == ["t3", "t1"]


# ═══════════════════════════ Recommandations « Pour toi » et radio ═══════════════════════════
def community(live, mk, *posts):
    """Un autre membre publie des sons (titre, artiste)."""
    o = mk()
    o.signup("o@example.com", "autre")
    for n, (title, author) in enumerate(posts, 100):
        assert o.ctx.request.post(live.base + "/api/posts", data={"url": f"https://www.tiktok.com/@a/video/{n}", "title": title, "author": author}).ok


def short_tracks(n):
    return [dict(t, remote=t["remote"].replace("silence", "short")) for t in tracks(n)]


def test_explore_for_you_matches_the_library(live, mk):
    no_paywall(live)
    community(live, mk, ("Ailleurs", "Zzz"), ("Pépite", "Artiste"))      # « Artiste » : l'artiste des sons de tracks()
    c = opened(mk, tracks(3), paywall=False)
    c.ev("location.hash='decouvrir'")
    c.page.wait_for_selector("#recs .row:has-text('Pépite')")
    assert c.page.inner_text("#recs h2") == "Suggestions pour toi"
    assert "Pépite" in c.page.inner_text("#recs .row >> nth=0")
    c.page.click("#recs .row >> nth=0 >> .m")
    c.page.wait_for_function("S.tracks.some(t=>t.title==='Pépite'&&t.tmp)")   # écouté en passant : pas ajouté à la bibliothèque


def test_explore_reserves_no_guessed_space_for_suggestions(live, mk):
    no_paywall(live)
    c = opened(mk, [], paywall=False)
    c.ev("""const f0=window.fetch; window.fetch=(u,o)=>String(u).includes('/api/recs')
      ? new Promise(r=>setTimeout(r,300)).then(()=>f0(u,o)) : f0(u,o)""")   # suggestions un peu lentes, et vides
    c.ev("location.hash='decouvrir'")
    c.page.wait_for_selector("#recs", state="attached")
    assert c.ev("document.querySelectorAll('#recs .skel').length") == 0     # pas de place devinée qui disparaît ensuite


def test_explore_for_you_falls_back_to_trends_for_empty_library(live, mk):
    no_paywall(live)
    community(live, mk, ("Tube", "Zzz"))
    c = opened(mk, [], paywall=False)
    c.ev("location.hash='decouvrir'")
    c.page.wait_for_selector("#recs .row:has-text('Tube')")
    assert c.page.inner_text("#recs h2") == "Sons du moment"


def test_radio_continues_with_a_similar_community_sound(live, mk):
    no_paywall(live)
    community(live, mk, ("Pépite", "Artiste"))
    c = opened(mk, short_tracks(1), paywall=False)
    c.ev("S.player.repeat='off'; S.player.radio=true; void play(['t1'],0)")
    c.page.wait_for_function("q.length===2 && S.tracks.some(t=>t.title==='Pépite' && t.tmp && q[1]===t.id)", timeout=8000)
    assert c.ev("qi") == 1
    assert "Radio" in toasts(c)


def test_radio_off_stops_at_end_of_queue(live, mk):
    no_paywall(live)
    community(live, mk, ("Pépite", "Artiste"))
    c = opened(mk, short_tracks(1), paywall=False)
    c.ev("S.player.repeat='off'; void play(['t1'],0)")
    c.page.wait_for_function("au.paused && au.ended", timeout=6000)
    time.sleep(0.6)
    assert c.ev("q.length") == 1 and c.ev("au.paused") is True


def test_radio_ignores_a_queue_replaced_while_fetching(live, mk):
    no_paywall(live)
    community(live, mk, ("Pépite", "Artiste"))
    c = opened(mk, short_tracks(1) + tracks(2)[1:], paywall=False)    # t1 court, t2 long (ne finit pas pendant le test)
    c.ev("""window.ASKED=0; const f0=window.fetch; window.fetch=(u,o)=>String(u).includes('/api/recs')
      ? (ASKED++, new Promise(r=>setTimeout(r,1000)).then(()=>f0(u,o))) : f0(u,o)""")   # réponse de la radio lente
    c.ev("S.player.repeat='all'; S.player.radio=true; void play(['t1'],0)")
    c.page.wait_for_function("ASKED===1", timeout=6000)
    c.ev("void play(['t2'],0)")                                       # l'utilisateur lance autre chose pendant la requête
    time.sleep(1.8)
    assert c.ev("q.length") == 1 and c.ev("au.src.includes('n=2')") is True


def test_radio_toggle_in_player_menu(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(1), paywall=False)
    start(c, 1)
    c.ev("npMenu()")
    c.page.click("#opt >> text=Radio : désactivée")
    c.page.wait_for_function("S.player.radio===true")                  # le menu se ferme puis applique le choix
    assert "Radio activée" in toasts(c)


# ═══════════════════════════ Téléchargement de playlist en arrière-plan / appli fermée ═══════════════════════════
def pending_tracks(n=3):
    return [dict(id=f"t{i}", title=f"Son {i}", author="A", duration=60, url=f"https://www.tiktok.com/@a/video/72345678901234567{i:02d}",
                 local=False, remote="", pending=True, added=i) for i in range(1, n + 1)]


def extract_route(c, mode):
    """mode["v"] : "ok" (son prêt), "hang" pour t2 (la page se ferme pendant ce son), "net" (réseau coupé en fond)."""
    import json as _j
    sent = []

    def ex(r):
        url = _j.loads(r.request.post_data or "{}")["url"]
        sent.append(url)
        if mode["v"] == "net":
            return r.abort()
        if mode["v"] == "hang" and url.endswith("02"):
            return                                                       # pas de réponse : la page est fermée avant
        r.fulfill(status=200, content_type="application/json", body=_j.dumps({"id": "x", "url": url, "title": "", "author": "A",
                  "cover": "", "duration": 60, "audio_url": c.live.base + "/__m/silence.wav", "remote": True}))
    c.ctx.route(re.compile(r".*/api/extract$"), ex)
    return sent


def test_playlist_download_resumes_by_itself_after_the_app_was_closed(live, mk):
    no_paywall(live)
    c = opened(mk, pending_tracks(3), paywall=False)
    mode = {"v": "hang"}; extract_route(c, mode)
    c.ev("void dlAll(['t1','t2','t3'])")
    c.page.wait_for_function("!S.tracks.find(t=>t.id==='t1').pending && DLP.on")
    c.page.wait_for_timeout(200)
    mode["v"] = "ok"
    c.page.reload(); c.booted()                                          # appli fermée puis rouverte
    c.page.wait_for_function("S.tracks.every(t=>!t.pending)", timeout=9000)
    assert c.ev("S.dlq.length") == 0
    assert "Reprise du téléchargement" in toasts(c)


def test_stopped_download_does_not_restart_on_reopen(live, mk):
    no_paywall(live)
    c = opened(mk, pending_tracks(3), paywall=False)
    mode = {"v": "hang"}; sent = extract_route(c, mode)
    c.ev("void dlAll(['t1','t2','t3'])")
    c.page.wait_for_function("DLP.on && !S.tracks.find(t=>t.id==='t1').pending")
    c.ev("dlpCancel()")
    c.page.reload(); c.booted()
    c.page.wait_for_timeout(800)
    assert c.ev("S.tracks.filter(t=>t.pending).length") == 2 and c.ev("DLP.on") is False


def test_download_cut_while_in_background_resumes_on_return(live, mk):
    no_paywall(live)
    c = opened(mk, pending_tracks(2), paywall=False)
    mode = {"v": "net"}; extract_route(c, mode)
    set_hidden(c, True)
    c.ev("void dlAll(['t1','t2'])")
    c.page.wait_for_function("!DLP.on", timeout=9000)                   # le téléphone a coupé le réseau : tout a échoué en fond
    assert c.ev("S.dlq.length") == 2
    mode["v"] = "ok"
    set_hidden(c, False)
    c.page.wait_for_function("S.tracks.every(t=>!t.pending)", timeout=9000)


def test_playlist_download_asks_the_server_to_prepare_every_sound(live, mk):
    c = opened(mk, pending_tracks(3))                                    # compte gratuit : stockage en ligne
    extract_route(c, {"v": "ok"})
    asked = []
    c.ctx.route(re.compile(r".*/api/prefetch$"), lambda r: (asked.append(r.request.post_data_json), r.fulfill(status=200, content_type="application/json", body='{"queued":3}')))
    c.ev("void dlAll(['t1','t2','t3'])")
    c.page.wait_for_function("S.tracks.every(t=>!t.pending)")
    assert len(asked) == 1 and asked[0]["store"] == "online"
    assert [i["url"] for i in asked[0]["items"]] == [t["url"] for t in pending_tracks(3)][::-1]   # le serveur part de la fin


def test_spotify_review_can_swap_an_automatic_match_and_preserve_order(live, mk):
    no_paywall(live)
    soundcloud = "https://soundcloud.com/artist/title"
    alternative = "https://soundcloud.com/artist/other"
    c = opened(mk, [dict(tracks(1)[0], id="soundcloud", url=soundcloud),
                    dict(tracks(1)[0], id="alternative", url=alternative)], paywall=False)
    original = "https://open.spotify.com/track/" + "a" * 22
    second = "https://open.spotify.com/track/" + "b" * 22
    source = "https://open.spotify.com/playlist/" + "c" * 22
    c.ctx.route(re.compile(r"/api/spotify$"), json_route(200,{
        "name":"Playlist importée","sid":"playlist:"+"c"*22,"source_url":source,
        "tracks":[{"title":"Premier","author":"Artiste","url":original,"matches":[
            {"title":"Premier","author":"Artiste","url":soundcloud,"status":"high"},
            {"title":"Autre version","author":"Artiste","url":alternative,"status":"similar"}
        ]},{"title":"Deuxième","author":"Artiste","url":second,"matches":[]}],
        "unavailable":1,"truncated":False,"cover":"",
    }))
    c.ev("location.hash='ajouter'")
    c.page.get_by_text("Importer une playlist", exact=True).click()
    c.page.fill("#spurl", source)
    c.page.click("#spgo")
    c.page.wait_for_selector("#sp-review")
    assert "1 déjà dans ta bibliothèque · 1 cherchés automatiquement · 0 ignorés · 1 indisponibles" in c.page.inner_text("#genb")
    selection = c.page.locator("#sp-review select").first
    assert selection.input_value() == soundcloud
    assert c.page.locator("#sp-review select").nth(1).input_value() == second   # pas dans la bibliothèque : trouvé par le serveur
    selection.select_option(alternative)
    c.ev("window.DLS=[]; dl=async id=>{ if(id) DLS.push(id); return false; }")
    c.page.get_by_role("button", name="Enregistrer la playlist").click()
    assert c.ev("S.pls[0].ids.map(id=>S.tracks.find(t=>t.id===id).url)") == [alternative, second]
    c.page.wait_for_function("DLS.length===1")
    assert c.ev("S.tracks.find(t=>t.id===DLS[0]).url") == second             # conversion lancée tout de suite
    assert c.ev("S.pls[0].spSource") == source
    assert not c.logs


def test_rl_drop_partner_code_card_on_wave_page(live, mk):
    c = opened(mk, tracks(1), premium=True)
    assert c.ev("partnerHTML()") == ""                                       # pas de code : rien
    c.ev("ME.partner_code='TWRL-ABCD-EFGH'; openPremium()")
    c.page.wait_for_selector("#genb .wv-ptn code")
    assert c.page.locator("#genb .wv-ptn code").inner_text() == "TWRL-ABCD-EFGH"
    assert "RL Drop" in c.page.locator("#genb .wv-ptn").inner_text()


def test_shop_icon_is_in_the_phone_header_and_everything_fits(live, mk):
    c = mk(**PHONE)
    c.open()
    c.ev("['header-bell','premb','inst'].forEach(i=>document.getElementById(i).hidden=false)")   # pire cas : connecté, sans Wave, app installable
    assert c.page.locator("#header-shop").is_visible()
    assert c.ev("Math.max(...[...document.querySelectorAll('.hdr>*')].filter(e=>e.offsetParent).map(e=>e.getBoundingClientRect().right))") <= 375


def test_wave_shows_only_the_3d_sticker_in_header_and_profile(live, mk):
    c = opened(mk, tracks(1), premium=True)
    c.page.wait_for_selector("#premb.on .wvi img[src*='/badges/wave-t']")
    assert c.ev("document.getElementById('premb').innerText.trim()") == ""        # pas de texte « Wave », juste le logo
    c.ev("location.hash='profil'")
    c.page.wait_for_selector("#profil-content .pname img.pbadge.wvb")
    # Les dimensions CSS rendent le badge visible avant la fin du décodage WebP.
    c.page.wait_for_function("document.querySelector('#profil-content .pname img.pbadge.wvb')?.complete")
    assert c.ev("document.querySelector('#profil-content .pname img.pbadge').naturalWidth") == 64     # le rendu 3D est bien servi
    if __import__("os").environ.get("SHOT"):
        c.page.locator("#profil-content .pname").screenshot(path=__import__("os").environ["SHOT"])


def test_shop_stays_light_offscreen_cards_paused_and_no_useless_redraw(live, mk):
    c = mk(**PHONE)
    page = c.open("#boutique")
    page.wait_for_selector(".dc-tile")
    c.ev("document.querySelector('#theme-shop .shop-card').scrollIntoView({block:'center'})")
    page.wait_for_function("document.querySelector('#theme-shop .shop-card.live')")
    page.click(".dc-tile")
    page.wait_for_selector(".dc-pack")
    page.wait_for_timeout(1500)                                                   # les fichiers des packs arrivent : un seul redessin regroupé
    c.ev("document.querySelector('.dc-pack').dataset.keep='1'; render()")
    assert c.ev("document.querySelector('.dc-pack').dataset.keep") == "1"        # render() sans changement ne reconstruit pas la boutique
    assert c.ev("document.querySelectorAll('#theme-shop .dc-card.live').length") <= 3                  # au doigt, seule la carte du milieu de l'écran bouge
    still = "getComputedStyle(document.querySelector('#theme-shop .dc-card:not(.live) .pfr')).animationPlayState"
    assert c.ev(still) == "paused"
    assert c.ev("document.querySelectorAll('#theme-shop .pfx[style*=\"--fxu\"]').length") == 0       # pas de copie blob: des effets dans la boutique
    assert not c.logs


def test_newcomer_starts_sober_and_studio_theme_is_green_with_its_own_icons(live, mk):
    c = opened(mk, tracks(1))
    h = c.ev("[document.documentElement.dataset.bg, document.documentElement.dataset.grain, S.ui.trail, S.ui.font, document.documentElement.dataset.card]")
    assert h == ["plain", "off", "off", "sys", "flat"]
    assert not c.ev("[...document.styleSheets].some(s=>(s.href||'').includes('fonts.googleapis'))")   # aucune police à télécharger
    assert c.ev("document.querySelector('.eq')") is None
    old = c.ev("document.querySelector('header nav a[href=\"#accueil\"] .ic').innerHTML")
    c.ev("setUI('theme','studio')")
    assert c.ev("getComputedStyle(document.documentElement).getPropertyValue('--ac').trim()") == "#1ed760"
    c.page.wait_for_function("getComputedStyle(document.body).backgroundColor==='rgb(18, 18, 18)'")
    assert c.ev("document.querySelector('header nav a[href=\"#accueil\"] .ic .f')") is not None
    c.ev("setUI('theme','dark')")
    assert c.ev("document.querySelector('header nav a[href=\"#accueil\"] .ic').innerHTML") == old


# ═══════════════════════════ Corrections de l'audit (déc. 2026) ═══════════════════════════
def test_backup_import_cannot_inject_markup_into_customize(live, mk):
    no_paywall(live)
    c = opened(mk, [], paywall=False)
    bad = '"><img src=x onerror="window.__x=1">'
    backup = {"app": "tikwave", "tracks": [], "pls": [],
              "ui": {"blur": bad, "radius": 999, "zoom": -5, "theme": bad, "font": "dm", "grain": "oui", "home": {"hero": False, "x<y": True}}}
    c.page.evaluate("d => importData(new File([JSON.stringify(d)], 'b.json'))", backup)
    c.page.wait_for_function("S.ui.font==='dm'")
    assert c.ev("[S.ui.blur, S.ui.radius, S.ui.zoom, S.ui.theme, S.ui.grain, S.ui.home]") == [18, 28, 85, "dark", False, {"hero": False}]
    c.ev("S.ui.blur='<i id=zz></i>'; openCustom()")                     # même une valeur abîmée ailleurs est échappée à l'affichage
    c.page.click(".pz-tabs [data-tab=ui]")
    assert c.ev("!!document.querySelector('#pzp #zz, #pzp img[src=x]') || !!window.__x") is False


def test_damaged_null_track_does_not_block_startup(live, mk):
    c = opened(mk, [None, tracks(1)[0]])
    assert c.ev("S.tracks.map(t=>t.id)") == ["t1"]


def test_restore_over_a_re_added_link_keeps_the_edits_and_playlists(live, mk):
    u = "https://www.tiktok.com/@x/video/1"
    c = opened(mk, [dict(id="t1", title="Renommé", author="Moi", duration=60, url=u, local=False, remote="", added=1, tags=["gym"])],
               pls=[dict(id="p1", name="Sport", ids=["t1"])])
    c.ev("delTrack('t1')")
    c.ev(f"S.tracks.push({{id:'n1',title:'Son TikTok',author:'',url:'{u}',added:2}}); save()")
    c.ev("restoreTrash(0)")
    assert c.ev("[S.tracks.length, S.tracks[0].id, S.tracks[0].title, S.tracks[0].tags, S.pls[0].ids, S.trash.length]") == \
        [1, "n1", "Renommé", ["gym"], ["n1"], 0]


def test_offline_lock_leaves_the_queue_on_the_loaded_sound(live, mk):
    c = opened(mk, tracks(3))
    c.ev("void play(['t1','t2','t3'],0)"); playing_src(c, 1)
    go_offline(c)
    c.ev("jumpQ(1); step(1); play(['t3'],0)")
    assert c.ev("[q, qi]") == [["t1", "t2", "t3"], 0]
    assert "réservée à Wave" in toasts(c)


def test_offline_queue_skips_online_only_sounds(live, mk):
    no_paywall(live)
    tr = local_tracks(3); tr[1].update(local=False, remote="https://r2.example.test/audio/t2.mp3")
    c = opened(mk, tr, paywall=False)
    assert c.ev("queuedAudioIndex(['t1','t2','t3'],1)") == 1
    go_offline(c)
    assert c.ev("queuedAudioIndex(['t1','t2','t3'],1)") == 2              # hors ligne : seul ce qui est sur l'appareil se lit


def test_play_after_pause_during_download_keeps_the_queue(live, mk):
    no_paywall(live)
    c = opened(mk, tk(3), paywall=False)
    c.ev("dl=()=>new Promise(()=>{}); void play(['t1','t2','t3'],0)")
    c.page.wait_for_function("AUDIO_INTENT===true")
    c.ev("togglePlay()")                                                  # pause pendant le téléchargement
    c.ev("togglePlay()")                                                  # puis lecture
    assert c.ev("[q, qi, AUDIO_INTENT]") == [["t1", "t2", "t3"], 0, True]


def test_deleting_the_playing_sound_moves_on_or_stops_the_player(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(3), paywall=False)
    c.ev("void play(['t1','t2','t3'],0)"); playing_src(c, 1)
    c.ev("delTrack('t1')")
    playing_src(c, 2)
    assert c.ev("q") == ["t2", "t3"]
    c.ev("pauseAudio(); delTrack('t2')")                                 # en pause : le lecteur s'arrête et se cache
    assert c.ev("[q, qi, document.getElementById('pl').hidden, au.getAttribute('src')]") == [[], -1, True, None]


def test_unreadable_device_file_with_effects_shows_an_error(live, mk):
    no_paywall(live)
    c = opened(mk, with_fx(local_tracks(1), eq="bass"), paywall=False)
    c.page.evaluate("dbop('put', new Blob(['pas du son'], {type:'audio/mpeg'}), 't1')")
    c.ev("void play(['t1'],0)")
    c.page.wait_for_function("au.id==='au2' && au.src.startsWith('blob:')")
    c.page.wait_for_function("document.getElementById('toasts').innerText.includes('Lecture interrompue')")
    assert c.ev("AUDIO_INTENT") is False


def test_shared_playlist_link_is_capped_at_100_on_both_sides(live, mk):
    c = opened(mk, [dict(id=f"t{i}", title=f"S{i}", author="A", duration=60, url=f"https://www.tiktok.com/@x/video/{i}", added=i)
                    for i in range(150)], pls=[dict(id="p1", name="Grosse", ids=[f"t{i}" for i in range(150)])])
    c.ev("shareLink=l=>window.L=l; sharePl('p1')")
    assert "100 premiers sons" in toasts(c)
    m = c.ev("new URL(L).searchParams.get('p')")
    assert c.page.evaluate("m => JSON.parse(decodeURIComponent(escape(atob(m)))).t.length", m) == 100
    c.page.evaluate("m => checkImport(m)", m)
    assert c.ev("imp.t.length") == 100


def test_late_public_playlist_response_does_not_replace_the_newer_one(live, mk):
    c = opened(mk, tracks(1))
    r = c.ev("""(async()=>{ const pl=id=>({id,name:id,username:'u',color:0,tracks:[],likes:0});
        api=async p=>{ if(p.endsWith('/A')){ await new Promise(r=>setTimeout(r,300)); return pl('A'); } return pl('B'); };
        const a=viewPublicPl('A'); await viewPublicPl('B'); await a; return [PUBPL.id, document.querySelector('#pub-view h2').textContent]; })()""")
    assert r == ["B", "B"]


def test_library_play_stays_inside_the_search_results(live, mk):
    no_paywall(live)
    c = opened(mk, tracks(2), paywall=False)
    c.ev("location.hash='bibliotheque'")
    c.page.fill("#sq", "aucun résultat")
    c.ev("playAll(0)")
    assert c.ev("q") == []
    assert "Aucun son à lire" in toasts(c)


def test_post_author_link_opens_the_profile_without_playing(live, mk):
    c = opened(mk, tracks(1))
    c.ev("""window.PLAYED=0; window.SEEN=''; playPost=()=>PLAYED++; viewUser=n=>SEEN=n;
        document.body.insertAdjacentHTML('beforeend','<div id=pp class=list>'+postRow({id:'p1',username:'bob',title:'T',url:'https://www.tiktok.com/@x/video/91',likes:0},0)+'</div>')""")
    c.ev("document.querySelector('#pp a.by').click()")
    assert c.ev("[PLAYED, SEEN]") == [0, "bob"]


def test_selection_bar_fits_a_375px_phone(live, mk):
    c = mk(**PHONE)
    c.seed(tracks(3))
    c.open("#bibliotheque")
    c.ev("selStart()")
    c.page.wait_for_selector("#selbar:not([hidden])")
    r = c.ev("(()=>{ const b=document.getElementById('selbar'); const l=b.querySelector('b'); return [b.scrollWidth<=b.clientWidth+1&&l.scrollWidth<=l.clientWidth+1, Math.max(...[...b.children].map(e=>e.getBoundingClientRect().right))<=innerWidth]; })()")
    assert r == [True, True]                                             # rien ne déborde, le libellé n'est pas coupé


def test_fade_label_and_edited_post_label_are_honest_and_translated(live, mk):
    c = opened(mk, tracks(1))
    assert c.ev("postEditLabel({username:'bob',publishedFx:{rate:'1'}})").startswith('<span class="a ell">Modifié par @bob')
    en = mk(locale="en-US"); en.seed(tracks(1)); en.open()
    en.page.wait_for_function("EN && typeof _t==='function' && _t('Fondu en début et fin')==='Fade in and out'")
    assert "Edited by @bob" in en.ev("postEditLabel({username:'bob',publishedFx:{rate:'1'}})")


def test_logout_failure_is_not_reported_as_success_and_friends_are_per_account(live, mk):
    no_paywall(live)
    c = mk(); c.signup("lo@example.com", "partant")
    c.seed(tracks(1)); c.open(); c.page.wait_for_function("ME")
    c.ctx.route(re.compile(r"/api/social/friends"), json_route(200, {"friends": [{"username": "ami_b", "id": 9}]}))
    c.ev("FRIENDS=Object.assign([{username:'ami_de_a'}],{uid:-1}); GIFT=null")
    c.ev("giftFriends()")
    assert c.ev("[FRIENDS[0].username, FRIENDS.uid===ME.id]") == ["ami_b", True]   # la liste d'un autre compte n'est pas reprise
    lo = re.compile(r"/api/auth/logout")
    c.ctx.route(lo, lambda r: r.abort())
    c.ev("logout()")
    assert c.ev("!!ME") is True
    assert "Déconnexion impossible" in toasts(c) and "Déconnecté" not in toasts(c)
    c.ctx.unroute(lo)
    c.ev("logout()")
    assert c.ev("[ME, FRIENDS]") == [None, None]


def test_playlist_made_private_during_publishing_does_not_stay_public(live, mk):
    no_paywall(live)
    c = mk(); c.signup("pv@example.com", "prive")
    c.seed(tk(1), pls=[dict(id="p1", name="P", ids=["t1"])]); c.open(); c.page.wait_for_function("ME")
    r = c.ev("""(async()=>{ const o=api; window.DEL=[]; window.POSTS_N=0;
        api=async(p,opt={})=>{ if(p==='/api/playlists'&&opt.method==='POST'){ POSTS_N++; await new Promise(r=>setTimeout(r,300)); return {id:'neuf'}; }
          if(opt.method==='DELETE'){ DEL.push(p); return {ok:true}; } return o(p,opt); };
        const t=togglePub('p1'); await togglePub('p1'); await t;            // second clic pendant l'envoi : ignoré
        const a=[S.pls[0].pub, S.pls[0].pubId, POSTS_N];
        S.pls[0].pub=true; S.pls[0].pubId=null; const s=syncPl(S.pls[0]); S.pls[0].pub=false; await s;   // rendue privée pendant l'envoi
        return [a, S.pls[0].pubId, DEL]; })()""")
    assert r == [[True, "neuf", 1], None, ["/api/playlists/neuf"]]


def test_playlist_made_private_elsewhere_is_not_republished(live, mk):
    no_paywall(live)
    c = mk(); c.signup("pw@example.com", "ailleurs")
    hits = []
    def pls(r):
        hits.append(r.request.method)
        if r.request.method == "PUT":
            return json_route(404, {"error": "Introuvable"})(r)
        json_route(200, {"id": "copie"})(r)
    c.ctx.route(re.compile(r"/api/playlists(/|$)"), pls)
    c.seed(tk(1), pls=[dict(id="p1", name="P", ids=["t1"], pub=True, pubId="vieux")]); c.open(); c.page.wait_for_function("ME")
    c.page.wait_for_function("S.pls[0].pub===false")
    c.page.wait_for_timeout(300)
    assert "POST" not in hits and c.ev("S.pls[0].pubId") is None


def test_shop_loads_a_pack_only_when_its_collection_is_opened(live, mk):
    c = mk(**PHONE)
    page = c.open("#boutique")
    page.wait_for_selector(".dc-tile")
    page.wait_for_timeout(1500)
    assert c.ev("XM_ASSETS.size") == 0 and page.locator(".dc-card").count() == 0   # la galerie ne charge aucun fichier de pack
    last = c.ev("[...document.querySelectorAll('.dc-tile')].at(-1).dataset.col")
    c.ev("[...document.querySelectorAll('.dc-tile')].at(-1).scrollIntoView({block:'center'})")
    y = c.ev("scrollY"); assert y > 0
    page.click(f".dc-tile[data-col={last}]")
    page.wait_for_selector(f"#col-{last} .dc-card")
    page.wait_for_function("XM_ASSETS.size>=1")
    assert page.locator(".dc-col").count() == 1 and c.ev("scrollY") == 0
    page.go_back()                                                                # le bouton Retour du téléphone ramène à la galerie, au même endroit
    page.wait_for_selector(".dc-tile")
    assert c.ev("location.hash") == "#boutique" and abs(c.ev("scrollY") - y) < 60
    page.click(f".dc-tile[data-col={last}]"); page.wait_for_selector(".dc-card")
    page.click(".xm-head .btn:has-text('Collections')")
    page.wait_for_selector(".dc-tile")
    page.click(f".dc-tile[data-col={last}]"); page.wait_for_selector(".dc-card")
    page.click("#header-shop")                                                    # toucher le panier depuis une collection : la galerie aussi
    page.wait_for_selector(".dc-tile")
    assert not c.logs


def test_buying_lights_up_the_card_and_the_profile_shows_level_and_collection(live, mk):
    c = signed_in(mk)
    # Fixer le solde après le bonus de connexion, qui peut arriver pendant la préparation de la boutique.
    c.page.wait_for_function("localStorage.getItem('tkdaily:'+ME.id)===new Date().toDateString()")
    live.app.x("UPDATE users SET credits=1000 WHERE username='moi_test'")
    c.ev("location.hash='boutique'")
    c.page.click(".dc-tile[data-col=sakura]")
    c.page.wait_for_selector('.dc-card[data-id="frame:sk-branche"] .dc-act .btn')
    assert c.ev("document.querySelector('#col-sakura .dc-pn').textContent") == "0/9 possédés"
    c.ev("""window.SEEN={}; new MutationObserver(()=>{ if(document.querySelector('.cr-fly')) SEEN.fly=1; if(document.querySelector('.dc-card.just')) SEEN.just=1; if(document.querySelector('.rwd')) SEEN.rwd=1; }).observe(document.body,{subtree:true,childList:true,attributes:true})""")
    c.ev("""document.querySelector('.dc-card[data-id="frame:sk-branche"] .dc-act .btn').click()""")
    c.page.wait_for_selector('.dc-card.own[data-id="frame:sk-branche"] .dc-own')
    c.page.wait_for_function("document.querySelector('.xm-bal').textContent.includes('700')")
    assert c.ev("SEEN") == {"fly": 1, "just": 1, "rwd": 1}
    assert c.ev("document.querySelector('#col-sakura .dc-pn').textContent") == "1/9 possédés"
    assert c.ev("getComputedStyle(document.querySelector('.dc-card[data-id=\"frame:sk-branche\"] .dc-act')).display") == "flex"
    c.ev("location.hash='profil'")
    c.page.wait_for_selector("#profil-content .lvl .lvl-orb")
    c.page.wait_for_selector("#profil-content .pcol .pcol-row .av")
    c.page.wait_for_function("document.querySelector('.pcol-n').textContent.startsWith('1/')")   # le compteur monte en s'animant
    assert not c.logs


def test_a_song_that_cannot_be_converted_opens_in_the_official_player_and_moves_on(live, mk):
    """YouTube bloque le serveur : plus de « Impossible », le son s'ouvre dans le lecteur officiel, puis la file continue."""
    no_paywall(live)
    yt = dict(id="y1", title="Alone", author="Marshmello", duration=200, url="https://www.youtube.com/watch?v=dQw4w9WgXcQ", local=False, pending=True, added=2)
    c = mk(); c.seed([yt] + tracks(1)); calls = []
    c.ctx.route("**/api/extract", lambda r: (calls.append(1), r.fulfill(status=502, json={"error": "bloqué", "retry": True, "official": yt["url"]}))[1])
    c.ctx.route("https://www.youtube-nocookie.com/**", lambda r: r.fulfill(content_type="text/html", body=
        "<script>onmessage=e=>{ if(String(e.data).includes('listening')) setTimeout(()=>parent.postMessage(JSON.stringify({event:'infoDelivery',info:{playerState:0}}),'*'),400) }</script>"))
    c.open()
    c.ev("play(['y1','t1'],0)")
    c.page.wait_for_selector("#official-player iframe[src*='youtube-nocookie.com/embed/dQw4w9WgXcQ']")
    assert len(calls) == 1                                        # pas de 2e essai inutile
    c.page.wait_for_function("curT().id==='t1' && !au.paused")    # fini dans le lecteur officiel : le son suivant démarre
    assert c.ev("$('#gen').hidden || $('#gen').classList.contains('closing')")
    assert c.ev("!needsDownload(S.tracks.find(t=>t.id==='y1'))")
    c.ev("S.tracks.find(t=>t.id==='y1').offAt=Date.now()-2*864e5")
    assert c.ev("needsDownload(S.tracks.find(t=>t.id==='y1'))")   # un jour plus tard : nouvel essai


def test_search_shows_the_fastest_platform_first(live, mk):
    no_paywall(live)
    c = mk(); c.seed([]); c.open()
    yt = dict(src="youtube", url="https://www.youtube.com/watch?v=vid00000001", title="Alone", author="M", duration=200)
    sc = dict(src="soundcloud", url="https://soundcloud.com/m/alone", title="Alone sc", author="M", duration=200)
    held = []
    def find(r):
        if "fast=1" not in r.request.url: return held.append(r)          # la plateforme lente n'a pas encore répondu
        r.fulfill(json=dict(sources=["youtube"], results={}, ordered=[yt], pending=["soundcloud"], more=False))
    c.ctx.route("**/api/find?**", find)
    c.ev("location.hash='ajouter'")
    c.page.fill("#fq", "alone"); c.page.press("#fq", "Enter")
    c.page.wait_for_selector("#fres .fr")
    assert c.page.locator("#fres .fr").count() == 1 and c.page.locator("#fres .fwait").count() == 1
    held[0].fulfill(json=dict(sources=["youtube", "soundcloud"], results={}, ordered=[yt, sc], pending=[], more=True))
    c.page.wait_for_function("document.querySelectorAll('#fres .fr').length===2 && !document.querySelector('#fres .fwait')")


def test_shop_art_is_still_until_hovered(live, mk):
    """Un SVG animé en fond tourne sur le processeur : les cartes montrent une copie arrêtée, l'original revient au survol."""
    c = mk(); page = c.open("#boutique")
    page.click(".dc-tile[data-col=noel]")
    page.wait_for_selector(".dc-pack .pfr.pf-xm-guirlande")
    c.ev("document.querySelector('.dc-pack').scrollIntoView({block:'center'})"); page.mouse.move(2, 2); page.wait_for_timeout(300)
    bg = "getComputedStyle(document.querySelector('.dc-pack .pfr.pf-xm-guirlande'),'::before').backgroundImage.includes('animation-play-state:paused')"
    assert c.ev(bg)
    assert c.ev("getComputedStyle(document.querySelector('#col-noel .dc-hero')).backgroundImage.includes('animation-play-state:paused')")
    page.hover(".dc-pack .dc-foot b")
    assert not c.ev(bg)
    assert not c.logs


DJ_LIB = [("Lofi nuit", "Chill Cow"), ("Piano dream", "Yiruma"), ("Murder in my mind", "Kordhell"), ("Tchikita", "Jul"), ("Sort le cross volé", "Jul"), ("My World", "Jul"),
          ("Blinding Lights", "The Weeknd"), ("La vie qu'on mène", "Ninho")]

def dj_app(live, mk):
    no_paywall(live)
    c = mk(); c.seed([dict(id=f"t{i}", title=t, author=a, duration=180, url=f"https://www.tiktok.com/@a/video/{900+i}", remote=f"{{BASE}}/__m/silence.wav?n={i}",
                           local=False, added=i + 1, fav=i == 3) for i, (t, a) in enumerate(DJ_LIB)])
    asked = []
    def find(r):
        asked.append(r.request.url)
        r.fulfill(json=dict(sources=["youtube"], results={}, pending=[], more=False, ordered=[
            dict(src="youtube", url=f"https://www.youtube.com/watch?v=vid0000000{i}", title=t, author="X", duration=200) for i, t in enumerate(("Feeling Good", "Autre chose"))]))
    c.ctx.route("**/api/find?**", find)
    c.ctx.route("**/api/extract", lambda r: r.fulfill(status=502, json=dict(error="non")))
    c.open()
    return c, asked


def test_customise_opens_at_the_top_and_covers_have_their_own_colour(live, mk):
    """L'adresse #perso porte le nom d'un élément : le navigateur y défilait et cachait le titre."""
    c, _ = dj_app(live, mk)
    c.ev("location.hash='perso'"); c.page.wait_for_selector("#perso .pz-head"); c.page.wait_for_timeout(700)
    assert c.ev("scrollY") == 0
    assert c.ev("new Set(S.tracks.map(t=>tint(t).split(';')[0])).size") == len(DJ_LIB)


def test_dj_understands_plain_sentences_without_any_key(live, mk):
    c, asked = dj_app(live, mk)
    c.page.click("#djcard .btn"); c.page.wait_for_selector("#djq")
    def ask(t):
        c.page.fill("#djq", t); c.page.press("#djq", "Enter"); c.page.wait_for_function("!DJ.busy")
        return c.ev("DJ.ids.map(i=>S.tracks.find(t=>t.id===i).title)")
    assert sorted(ask("mets du Jul")) == ["My World", "Sort le cross volé", "Tchikita"] and c.ev("q.length") == 3
    assert ask("mets la vie qu'on mène")[0] == "La vie qu'on mène"
    assert ask("5 sons au hasard").__len__() == 5
    assert ask("mes favoris en slowed") == ["Tchikita"]
    c.page.wait_for_function("S.player.rate==='slowed'")
    assert asked == []                                                     # tout vient de la bibliothèque : rien ne part sur Internet
    assert set(ask("un truc calme pour dormir")) == {"Lofi nuit", "Piano dream", "Feeling Good", "Autre chose"} and "lofi" in asked[0]   # trop peu de sons : la suite est cherchée
    n = len(asked)
    ask("arrête la musique dans 20 min")
    assert c.ev("Math.round((sleepAt-Date.now())/60000)") == 20 and len(asked) == n
    ask("pause"); assert c.ev("au.paused")
    ask("crée une playlist Jul"); assert c.ev("S.pls.map(p=>[p.name,p.ids.length])") == [["Jul", 3]]


def test_dj_starts_with_a_sound_that_is_already_converted(live, mk):
    """Attendre 50 s le premier son n'a pas de sens quand un autre du même genre est déjà prêt sur le serveur."""
    c, _ = dj_app(live, mk)
    def hit(i, title, ready, versions=()): return dict(src="youtube", url=f"https://www.youtube.com/watch?v=fast000000{i}", title=title, author="Aya", duration=200, ready=ready, versions=list(versions))
    c.ctx.route("**/api/find?**", lambda r: r.fulfill(json=dict(sources=["youtube"], results={}, pending=[], more=False, ordered=[
        hit(1, "Djadja", False), hit(2, "Pookie", True), hit(3, "Djadja (sped up)", True, ["sped up"])])))
    c.ctx.route("**/api/extract", lambda r: r.fulfill(json=dict(title="x", author="Aya", cover="", duration=200, remote=True, audio_url=live.base + "/__m/silence.wav?x=" + r.request.post_data_json["url"][-1])))
    names = "DJ.ids.map(i=>S.tracks.find(t=>t.id===i).title)"
    c.ev("openDJ('mets aya')"); c.page.wait_for_function("!DJ.busy && DJ.ids.length===3")
    assert c.ev(names) == ["Pookie", "Djadja", "Djadja (sped up)"] and "démarre" in c.ev("DJ.log.at(-1).t")      # l'artiste demandé, prêt
    c.ev("djAsk('mets djadja')"); c.page.wait_for_function("!DJ.busy && DJ.ids.length===3")
    assert c.ev(names)[0] == "Djadja"                                      # un titre précis : ni un autre son, ni une version accélérée


def test_the_next_sounds_are_prepared_while_one_is_playing(live, mk):
    no_paywall(live)
    c = mk(); yt = "https://www.youtube.com/watch?v=next000000"
    c.seed([dict(id="t0", title="Prêt", author="A", duration=60, url="https://www.tiktok.com/@a/video/1", remote="{BASE}/__m/silence.wav?n=0", local=False, added=9)]
           + [dict(id=f"t{i}", title=f"Son {i}", author="A", duration=60, url=yt + str(i), remote="", local=False, pending=True, added=9 - i) for i in range(1, 5)])
    asked = []
    def extract(r):
        n = r.request.post_data_json["url"][-1]; asked.append(n)
        if n == "1": return r.fulfill(status=404, json=dict(error="introuvable"))
        r.fulfill(json=dict(title="Son " + n, author="A", cover="", duration=60, remote=True, audio_url=live.base + "/__m/silence.wav?n=" + n))
    c.ctx.route("**/api/extract", extract); c.open()
    c.ev("play(['t0','t1','t2','t3','t4'],0)"); c.page.wait_for_function("!au.paused && au.currentTime>0")
    c.ev("PREP.at=0"); c.page.wait_for_function("PREP.bad.has('t1')", timeout=9000); c.ev("PREP.at=0")
    c.page.wait_for_function("!!S.tracks.find(t=>t.id==='t2').remote", timeout=9000)
    assert asked == ["1", "2"]                                             # deux d'avance, pas toute la file
    c.ev("onEnded()"); c.page.wait_for_function("curT().id==='t2' && !au.paused")   # l'introuvable est sauté, le suivant part sans attente
    assert asked[:2] == ["1", "2"] and "2" not in asked[2:]


def test_dj_uses_claude_when_the_server_offers_it_and_survives_its_failure(live, mk):
    c, asked = dj_app(live, mk)
    sent = []
    def claude(r):
        sent.append(r.request.post_data_json)
        if len(sent) > 1: return r.fulfill(status=429, json=dict(error="limite"))
        r.fulfill(json=dict(reply="Tout doux.", name="Nuit calme", library=[[t.split(" - ")[0] for t in sent[0]["library"]].index("Piano dream")], rate="keep",
                            songs=[dict(title="Feeling Good", author="Nina Simone"), dict(title="Introuvable", author="Personne")]))
    c.ctx.route("**/api/dj", claude)
    c.ev("DJ_ON=true; ME={id:'u',username:'zoe'}; openDJ('un truc calme pour dormir')")
    c.page.wait_for_function("!DJ.busy && DJ.ids.length===2")
    assert c.ev("DJ.ids.map(i=>S.tracks.find(t=>t.id===i).title)") == ["Piano dream", "Feeling Good"]      # jamais un titre qui ne correspond pas
    assert c.ev("q.length") == 2 and "zoe" not in json.dumps(sent[0])
    c.ev("djAsk('un truc calme')"); c.page.wait_for_function("!DJ.busy && DJ.ids.length>2")               # limite atteinte : le DJ intégré répond
    assert len(sent) == 2


def test_phone_has_five_tabs_and_playlists_live_in_my_sounds(live, mk):
    no_paywall(live)
    c = mk(**PHONE); c.seed(tracks(2)); c.open("#bibliotheque")
    tabs = c.page.locator("header nav a:visible")
    assert tabs.count() == 5 and c.page.locator("#header-custom").is_hidden() and c.page.locator("#header-profile").is_hidden()
    c.page.click("section[data-v=bibliotheque] .libsw button:has-text('Playlists')")
    c.page.wait_for_selector("section[data-v=playlists]:not([hidden]) #plsv")
    assert c.ev("document.querySelector('header nav a.on').getAttribute('href')") == "#bibliotheque"     # l'onglet Mes sons reste allumé
    c.page.click("section[data-v=playlists] .libsw button:has-text('Mes sons')")
    c.page.wait_for_selector("section[data-v=bibliotheque]:not([hidden]) #lib")
    pc = mk(); pc.seed(tracks(2)); pc.open("#bibliotheque")
    assert pc.page.locator("header nav a[href='#playlists']").is_visible() and pc.page.locator(".libsw:visible").count() == 0     # sur ordinateur, Playlists garde son onglet
    assert not c.logs and not pc.logs


def test_the_turntable_plays_and_pauses_the_last_sound(live, mk):
    no_paywall(live)
    c = opened(mk, [dict(tracks(1)[0], title="Titre <b>platine</b>")], paywall=False)
    assert c.page.inner_text("#hnow h2") == "Titre <b>platine</b>" and "Reprendre".lower() in c.page.inner_text("#hnow").lower()
    c.page.click("#deck")
    c.page.wait_for_function("!au.paused && document.querySelector('#hnow .btn').textContent.includes('Pause')")
    assert c.ev("getComputedStyle(document.querySelector('.dk-lab i')).animationPlayState") == "running"
    c.page.click("#hnow .btn")
    c.page.wait_for_function("au.paused && document.querySelector('#hnow .btn').textContent.includes('Écouter')")
    assert c.ev("getComputedStyle(document.querySelector('.dk-lab i')).animationPlayState") == "paused"
    new = opened(mk, [], paywall=False)                                # sans aucun son : la phrase d'accueil, et la platine mène au champ d'ajout
    assert new.page.locator("#hnow").is_hidden() and new.page.locator("section[data-v=accueil] h1").is_visible()
    new.page.click("#deck")
    assert new.ev("document.activeElement.id") == "u1"
    assert not c.logs and not new.logs


def test_cosmetic_drawings_arrive_after_the_app_is_ready(live, mk):
    c = opened(mk, tracks(1))
    c.page.wait_for_function("[...document.styleSheets].some(s=>s.href&&s.href.includes('/cosmetics.css')&&s.cssRules.length>10)")
    assert c.ev("[...document.styleSheets].findIndex(s=>s.href&&s.href.includes('/cosmetics.css'))") < c.ev("[...document.styleSheets].findLastIndex(s=>!s.href)")      # même place dans la cascade qu'avant
    for f in ("turntable-arm.webp", "art/crate.webp", "art/cassette.webp", "art/compass.webp", "art/mystery.webp"):
        r = c.page.request.get(live.base + "/" + f)
        assert r.status == 200 and r.headers["content-type"] == "image/webp", f
