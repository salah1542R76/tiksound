"""Tests isolés de la préparation v52. Voir docs/RELEASE-52.md."""
from pathlib import Path
import shutil
import pytest
from flask import send_file
from e2e_front import browser, live, mk, MEDIA

ID = "11dFghVXANMlKmJXsNCbNl"


def test_shared_links_and_deduplication(live, mk):
    c = mk()
    c.open("#ajouter")
    links = ["https://open.spotify.com/intl-fr/track/"+ID+"?si=123", "spotify:track:"+ID,
             "https://music.apple.com/fr/album/titre/42?i=17", "https://www.deezer.com/fr/track/1",
             "https://www.tiktok.com/share/video/7284541234?test=1", "https://m.soundcloud.com/u/track,",
             "https://youtu.be/abcdefghijk?si=test", "https://www.youtube.com/shorts/abcdefghijk",
             "https://open.spotify.com.evil.example/track/"+ID]
    assert c.page.evaluate("links=>linksIn(links.join(' '))", links) == [
        "https://open.spotify.com/track/"+ID, "https://music.apple.com/fr/song/17",
        "https://www.deezer.com/track/1", "https://www.tiktok.com/@_/video/7284541234",
        "https://soundcloud.com/u/track", "https://www.youtube.com/watch?v=abcdefghijk"]
    assert not c.logs


def test_playlist_goes_to_review_from_home(live, mk):
    c = mk()
    c.ctx.route("**/api/spotify",lambda r:r.fulfill(json={"sid":"playlist:"+ID,"name":"Mix",
        "tracks":[{"title":"Test","url":"https://open.spotify.com/track/"+ID}]}))
    page = c.open()
    page.fill("#u1","https://open.spotify.com/intl-fr/playlist/"+ID+"?si=abc")
    page.press("#u1","Enter")
    page.locator("#sp-review").wait_for()
    assert c.ev("location.hash")=="#ajouter" and c.ev("S.tracks.length")==0
    assert not c.logs


def test_failed_import_leaves_link_without_ghost_track(live,mk):
    c=mk()
    c.ctx.route("**/api/stream-source",lambda r:r.fulfill(json={"title":"Test","author":"Artiste"}))
    c.ctx.route("**/api/extract",lambda r:r.fulfill(status=400,json={"error":"Lien indisponible"}))
    page=c.open("#ajouter")
    link="https://soundcloud.com/artist/song"
    page.fill("#u2",link)
    page.click("#go")
    page.locator("#prog .err").wait_for()
    assert "Lien indisponible" in page.locator("#prog").inner_text()
    assert page.input_value("#u2")==link and c.ev("S.tracks.length")==0
    assert not c.ev("DLP.on") and not c.logs


def test_web_audio_with_real_ffmpeg_and_fixture_sources(live, mk, monkeypatch):
    """Le fournisseur externe est simulé. Le transfert HTTP, ffmpeg, IndexedDB et Web Audio sont réels."""
    app=live.app
    if not hasattr(app.yt_dlp, "version"):
        pytest.skip("yt-dlp requis")
    ff=shutil.which("ffmpeg") or pytest.importorskip("imageio_ffmpeg").get_ffmpeg_exe()
    monkeypatch.setattr(app,"paywall_on",lambda: False)
    monkeypatch.setattr(app,"R2_OK",False)
    app.app.add_url_rule("/fixture.wav","fixture",lambda:send_file(Path(MEDIA)/"long.wav",mimetype="audio/wav"))
    class Local(app.yt_dlp.YoutubeDL):
        def __init__(self,opts):
            super().__init__(dict(opts, ffmpeg_location=ff, quiet=True, noprogress=True))
        def extract_info(self,url,*args,**kwargs):
            return super().extract_info(live.base+"/fixture.wav",*args,**kwargs)
    monkeypatch.setattr(app.yt_dlp,"YoutubeDL",Local)
    monkeypatch.setattr(app,"search_candidates",lambda prefix,*a:[dict(
        url="https://soundcloud.com/a/test",title="Test",chan="Artist",duration=0,src=prefix)])
    c=mk()
    c.ctx.route("**/api/stream-source",lambda r:r.fulfill(status=502,json={"error":"Retard"}))
    c.ctx.route("**/api/spotify",lambda r:r.fulfill(json={"tracks":[
        {"url":"https://open.spotify.com/track/"+ID,"title":"Test","author":"Artist","duration":0}]}))
    page=c.open("#ajouter")
    page.fill("#u2","\n".join(["https://www.tiktok.com/@a/video/1","https://soundcloud.com/artist/song",
        "https://youtu.be/abcdefghijk","spotify:track:"+ID]))
    page.click("#go")
    page.wait_for_function("!converting && DLP.done===4",timeout=60000)
    assert c.ev("S.tracks.filter(t=>t.local&&!t.pending).length")==4, page.locator("#prog").inner_text()
    assert page.input_value("#u2")==""
    for i in range(4):
        c.ev(f"void play([S.tracks[{i}].id],0)")
        page.wait_for_function(f"curT().id===S.tracks[{i}].id && au.currentTime>0 && !au.paused && au.src.startsWith('blob:')")
    c.ev("openFx()")
    for mode in ("bass","voice"):
        page.locator(f'#genb [data-eq="{mode}"]').click()
    page.wait_for_function("au===au2 && !au.paused && FX.lo.gain.value>0 && FX.mid.gain.value>0")
    assert not c.logs
