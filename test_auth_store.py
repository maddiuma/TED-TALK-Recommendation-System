import auth_store


def test_register_login_and_duplicate_username(tmp_path, monkeypatch):
    monkeypatch.setattr(auth_store, "DB_PATH", tmp_path / "accounts.sqlite3")
    auth_store.initialize_db()
    auth_store.register("alice_01", "correct-horse-123")
    assert auth_store.authenticate("alice_01", "correct-horse-123")
    assert not auth_store.authenticate("alice_01", "wrong-password")
    try:
        auth_store.register("alice_01", "another-password")
    except ValueError as exc:
        assert "already registered" in str(exc)
    else:
        raise AssertionError("duplicate username should be rejected")


def test_user_preferences_are_isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(auth_store, "DB_PATH", tmp_path / "accounts.sqlite3")
    auth_store.initialize_db()
    auth_store.register("alice", "password-123")
    auth_store.register("bobby", "password-456")
    auth_store.save_rating("alice", "talk-1", 5)
    auth_store.set_saved("alice", "talk-1", True)
    auth_store.save_interests("alice", ["Technology", "Science"])
    auth_store.save_rating("bobby", "talk-2", 2)
    alice = auth_store.load_user_data("alice")
    bobby = auth_store.load_user_data("bobby")
    assert alice == ({"talk-1": 5}, ["talk-1"], ["Science", "Technology"])
    assert bobby == ({"talk-2": 2}, [], [])


def test_dataset_profile_can_be_linked_once(tmp_path, monkeypatch):
    monkeypatch.setattr(auth_store, "DB_PATH", tmp_path / "accounts.sqlite3")
    auth_store.initialize_db()
    auth_store.register("researcher01", "password-123", dataset_user_id="user_01")
    assert auth_store.dataset_user_for_account("researcher01") == "user_01"
    try:
        auth_store.register("researcher02", "password-456", dataset_user_id="user_01")
    except ValueError:
        pass
    else:
        raise AssertionError("a dataset profile must not be linked to multiple accounts")


def test_watch_history_is_account_scoped_and_clearable(tmp_path, monkeypatch):
    monkeypatch.setattr(auth_store, "DB_PATH", tmp_path / "accounts.sqlite3")
    auth_store.initialize_db()
    auth_store.register("alice", "password-123")
    auth_store.register("bobby", "password-456")
    auth_store.record_watch_click("alice", "talk-1", "Talk One", "Speaker A", "https://www.ted.com/talks/example")
    assert len(auth_store.load_watch_history("alice")) == 1
    assert auth_store.load_watch_history("bobby") == []
    auth_store.clear_watch_history("alice")
    assert auth_store.load_watch_history("alice") == []
