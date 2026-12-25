def test_limits(client):
    assert client.get("/api/export/limits").json() == {
        "track_bytes": 100_000_000, "card_bytes": 500_000_000, "card_seconds": 18_000, "card_tracks": 100}
