"""Régressions liées aux liens partagés, au cache et aux éditions 3D."""
import gzip
import io
import json
from pathlib import Path

import pytest
from PIL import Image
import christmas_shop
import spotify_import as si
from test_prefetch import fake_extraire, wait_for

TRACK = "11dFghVXANMlKmJXsNCbNl"


def test_prefetch_accepts_all_single_track_sources(app, make_client, monkeypatch):
    app.R2_OK = True
    seen = fake_extraire(app, monkeypatch)
    urls = ["https://open.spotify.com/intl-fr/track/" + TRACK, "https://www.tiktok.com/@a/video/1",
            "https://soundcloud.com/user/song", "https://youtu.be/abcdefghijk",
            "https://music.apple.com/fr/album/album/42?i=67", "https://deezer.com/fr/track/1",
            "https://youtu.be/abcdefghijk?si=x", "https://unrelated.example/song"]
    r = make_client().post("/api/prefetch", json={"store":"online","items":[{"url":u,"title":"Music"} for u in urls]})
    assert r.json["queued"] == 6 and wait_for(lambda: len(seen) == 6)
    assert seen[4][0]["url"] == "https://music.apple.com/fr/song/67"


def test_shared_tiktok_canonical(app, monkeypatch):
    monkeypatch.setattr(app, "suivre", lambda u: "https://m.tiktok.com/share/video/12345/?share=tr")
    assert app.trouver_lien("TikTok https://vm.tiktok.com/test/") == "https://www.tiktok.com/@_/video/12345"
    assert app.trouver_lien("https://www.tiktok.com/@x/photo/12345/#abc") == "https://www.tiktok.com/@x/photo/12345"


def test_spotify_embed_handles_attribute_changes_and_missing_rows(monkeypatch):
    entity = {"trackList":[None, {"uri":"spotify:track:"+TRACK,"title":"Titre","duration":321000}],
              "coverArt":{"sources":[{"url":"https://i.scdn.co/image/d"}]}}
    html = "<script nonce='x' type='application/json' id='__NEXT_DATA__'>" + json.dumps({"entity":entity}) + "</script>"
    class Read:
        def open(self,*a,**kw):
            return io.BytesIO(html.encode())
    monkeypatch.setattr(si,"build_opener",lambda *a: Read())
    d=si.read_embed("playlist",TRACK)
    assert d["unavailable"]==1 and d["tracks"][0]["duration"]==321


def test_search_does_not_replace_an_original_with_a_cover_or_unrelated_track(app,monkeypatch):
    def results(*a):
        return [dict(url="https://soundcloud.com/u/abc",title=t,duration=200,chan="Artist",src="scsearch")
                for t in ("Song (Cover)", "Different", "Song (Remix)")]
    monkeypatch.setattr(app,"search_candidates",results)
    monkeypatch.setattr(app.yt_dlp,"YoutubeDL",lambda *a: pytest.fail("mauvais titre téléchargé"))
    assert app.audio_from_search({"outtmpl":"audio/m.%(ext)s"},"Song","Artist",200) is None


def test_header_compression_keeps_304_and_language(make_client):
    c=make_client()
    raw=c.get("/")
    h={"Accept-Encoding":"gzip"}
    page=c.get("/", headers=h)
    assert page.headers["Content-Encoding"]=="gzip" and gzip.decompress(page.data)==raw.data
    assert len(page.data)<len(raw.data)*.42 and page.headers["ETag"]!=raw.headers["ETag"]
    assert c.get("/",headers={**h,"If-None-Match":page.headers["ETag"]}).status_code==304
    assert not c.get("/",headers={"Accept-Encoding":"gzip;q=0"}).headers.get("Content-Encoding")
    brotli=pytest.importorskip("brotli")
    br=c.get("/",headers={"Accept-Encoding":"br, gzip"})
    assert br.headers["Content-Encoding"]=="br" and brotli.decompress(br.data)==raw.data and len(br.data)<len(page.data)


def test_the_page_is_sent_without_its_comment_lines(make_client):
    html=make_client().get("/").get_data(as_text=True)
    assert not [l for l in html.splitlines() if l.lstrip().startswith("//")] and "function renderHome(){" in html


def test_all_enamel_frames_are_transparent_and_served_by_release_date(make_client):
    root=Path(__file__).resolve().parents[1]
    c=make_client()
    assert c.get("/turntable.webp?v=1").mimetype=="image/webp"
    live=c.get("/api/shop/christmas").json["assets"]
    for pack in christmas_shop.PACKS:
        for asset,size in (("enamel",(400,400)),("scene",(360,262)),("spark",(80,80))):
            path=root/"packs"/pack/f"{asset}.webp"
            with Image.open(path) as im:
                assert im.size==size and im.mode=="RGBA"
                assert im.getchannel("A").getextrema()==(0,255)
                if asset=="enamel":
                    assert im.crop((146,146,254,254)).getchannel("A").getbbox() is None
                assert path.stat().st_size<35_000
            r=c.get(f"/packs/{pack}/{asset}.webp")
            assert r.status_code==(200 if pack in live else 404)


def test_local_match_does_not_repeat_network_search(app, make_client, monkeypatch):
    def no_call(*args):
        pytest.fail("un appel au catalogue a été effectué")
    monkeypatch.setattr(app, "find_yt", no_call)
    monkeypatch.setattr(app, "find_sc", no_call)
    r = make_client().get("/api/find?scope=tikwave&q=Alone")
    assert r.status_code == 200 and not r.json["unavailable"] and not r.json["sources"]


def test_short_soundcloud_reaches_extraction_with_a_canonical_url(app, make_client, monkeypatch):
    song = "https://soundcloud.com/artist/song"
    monkeypatch.setattr(app, "resolve_soundcloud_link", lambda raw: song)
    monkeypatch.setattr(app, "convert_file", lambda url, *args, **kw: app.jsonify(url=url))
    r = make_client().post("/api/extract", json={"url":"https://on.soundcloud.com/a-b_C?si=test"})
    assert r.json["url"] == song


def test_short_spotify_redirect_is_limited_to_spotify(monkeypatch):
    requested = []
    class Redirect:
        def open(self, request, timeout):
            requested.append(request.full_url)
            loc = "https://spotify.app.link/xyz" if len(requested)==1 else "https://open.spotify.com/track/"+TRACK
            raise si.HTTPError(request.full_url, 302, "", {"Location":loc}, None)
    monkeypatch.setattr(si, "build_opener", lambda *a: Redirect())
    assert si.resolve_short("https://spotify.link/abc") == "https://open.spotify.com/track/"+TRACK
    assert requested == ["https://spotify.link/abc","https://spotify.app.link/xyz"]


def test_spotify_cover_is_read_from_its_new_place(monkeypatch):
    # Depuis fin 2026 la page d'un titre ou d'un album n'a plus « coverArt » : la pochette est dans « visualIdentity »
    entity = {"trackList":[{"uri":"spotify:track:"+TRACK,"title":"Titre","duration":1000}], "coverArt":None,
              "visualIdentity":{"image":[{"url":"https://image-cdn-fa.spotifycdn.com/image/s","maxHeight":64,"maxWidth":64},
                                         {"url":"https://image-cdn-fa.spotifycdn.com/image/m","maxHeight":300,"maxWidth":300}]}}
    html = "<script id='__NEXT_DATA__'>" + json.dumps({"entity":entity}) + "</script>"
    class Read:
        def open(self,*a,**kw):
            return io.BytesIO(html.encode())
    monkeypatch.setattr(si,"build_opener",lambda *a: Read())
    d=si.read_embed("album",TRACK)
    assert d["cover"].endswith("/m") and d["tracks"][0]["cover"].endswith("/m")


def test_catalog_artwork_and_release_dates(make_client):
    root=Path(__file__).resolve().parents[1]
    c=make_client()
    live=c.get("/api/shop/christmas").json["assets"]
    for pack in christmas_shop.PACKS:
        for name,size in [("panorama",(1200,270)),("vitrine",(520,380))]:
            path=root/"packs"/pack/f"{name}.webp"
            with Image.open(path) as im:
                assert im.size==size, (path,im.size)
                assert path.stat().st_size<65000
            response=c.get(f"/packs/{pack}/{name}.webp")
            assert response.status_code==(200 if pack in live else 404)
