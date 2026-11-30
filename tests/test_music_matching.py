from music_match import rank_search, recording_matches


def track(title, url, author="Beyoncé", duration=200, **extra):
    return {"title": title, "url": url, "author": author, "duration": duration, **extra}


def test_spelling_accent_and_music_version_ranking():
    original = track("Déjà Vu", "original")
    remix = track("Déjà Vu (Remix)", "remix")
    wrong = track("Jealous", "wrong")
    assert rank_search("beyonce deja vuu", [wrong, remix, original, original]) == [original, remix, wrong]
    assert rank_search("bey deja vu remix", [original, remix])[0] == remix


def test_only_same_version_and_consistent_metadata_auto_match():
    original = track("Halo", "target")
    exact = track("Beyoncé - Halo (Official Video)", "exact")
    remix = track("Halo (Remix)", "remix")
    cover = track("Halo (Cover)", "cover")
    ambiguous = track("Halo", "ambiguous", duration=0)
    results = recording_matches(original, [remix, ambiguous, cover, exact])
    assert results[0]["url"] == "exact"
    assert [r["url"] for r in results if r["status"] == "high"] == ["exact"]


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
