from music_match import distinct_catalog_tracks, rank_search, recording_matches


def track(title, url, author="Beyoncé", duration=200, **extra):
    return {"title": title, "url": url, "author": author, "duration": duration, **extra}


def test_spelling_accent_and_music_version_ranking():
    original = track("Déjà Vu", "original")
    remix = track("Déjà Vu (Remix)", "remix")
    wrong = track("Jealous", "wrong")
    assert rank_search("beyonce deja vuu", [wrong, remix, original, original]) == [original, remix, wrong]
    assert rank_search("bey deja vu remix", [original, remix])[0] == remix


def test_search_prefers_audio_and_keeps_distinct_versions():
    lyrics = track("Beyoncé - Déjà Vu (Lyrics)", "lyrics")
    official = track("Beyoncé – Déjà Vu (Official Audio)", "official", duration=202)
    remix = track("Beyoncé - Déjà Vu (Remix)", "remix")
    unrelated = track("Déjà", "unrelated")
    ranked = rank_search("beyonce deaj vu", [lyrics, remix, unrelated, official])
    assert ranked[0] == official
    assert list(distinct_catalog_tracks(ranked)) == [official, remix, unrelated]
    assert rank_search("beyonce deja vu lyrics", [official, lyrics])[0] == lyrics


def test_artist_upload_beats_reuploads_that_copy_a_typo():
    typo = track("Marshmelo - Alone", "typo", author="Ade Candra")
    typo2 = track("MARSHMELO ALONE", "typo2", author="MASTER TMG")
    official = track("Marshmello - Alone (Official Music Video)", "official", author="Marshmello")
    assert rank_search("marshmelo alone", [typo, typo2, official])[0] == official
    assert rank_search("marshmello alone", [typo, typo2, official])[0] == official


def test_only_same_version_and_consistent_metadata_auto_match():
    original = track("Halo", "target")
    exact = track("Beyoncé - Halo (Official Video)", "exact")
    remix = track("Halo (Remix)", "remix")
    cover = track("Halo (Cover)", "cover")
    ambiguous = track("Halo", "ambiguous", duration=0)
    results = recording_matches(original, [remix, ambiguous, cover, exact])
    assert results[0]["url"] == "exact"
    assert [r["url"] for r in results if r["status"] == "high"] == ["exact"]


def test_one_word_title_is_found_under_an_official_visualizer_or_another_channel():
    """« Earrings » de Malcolm Todd : quatre bonnes copies trouvées, toutes rejetées, donc aucun lecteur officiel."""
    target = track("Earrings", "target", author="Malcolm Todd", duration=151)
    official = track("Malcolm Todd - Earrings (Official Visualizer)", "official", author="Malcolm Todd", duration=152)
    reupload = track("Malcolm Todd - Earrings", "reupload", author="LatinHype", duration=152)
    other = track("Malcolm Todd - Chest Pain", "other", author="Malcolm Todd", duration=151)
    status = {r["url"]: r["status"] for r in recording_matches(target, [other, reupload, official])}
    assert status["official"] == status["reupload"] == "high"
    assert status.get("other") in (None, "review")


def test_paginated_search_reuses_provider_call(app, make_client, monkeypatch):
    candidates = [track(f"Halo {i}", f"https://soundcloud.com/dj/halo-{i}", src="soundcloud") for i in range(8)]
    calls = []
    monkeypatch.setattr(app, "find_yt", lambda _: [])

    def soundcloud(query):
        calls.append(query)
        return candidates

    monkeypatch.setattr(app, "find_sc", soundcloud)
    client = make_client()
    first = client.get("/api/find?q=Halo").json
    second = client.get("/api/find?q=Halo&page=1").json
    assert first["more"] and len(first["results"]["soundcloud"]) == 5
    assert not second["more"] and len(second["results"]["soundcloud"]) == 3
    assert {item["url"] for item in first["ordered"]}.isdisjoint(item["url"] for item in second["ordered"])
    assert calls == ["Halo"]
