
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from app.services.firebase.mock_repository import MockScoreRepository
from app.services.firebase.base import GameRecord


def make_record() -> GameRecord:
    return GameRecord(
        id="session_concurrent_001",
        game_session_id="session_concurrent_001",
        user_id="user_concurrent_test",
        game_id="plants",
        game_name="Plants",
        target_id="plants_01",
        attempts=2,
        is_success=True,
        points=10,
        played_at=datetime.now(timezone.utc),
    )


def test_concurrent_duplicate_sessions_add_points_once():
    repo = MockScoreRepository()
    record = make_record()

    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(
            executor.map(
                repo.save_game,
                [record] * 10,
            )
        )

    assert repo.get_user_total(record.user_id) == 10
    assert len(repo.get_history(record.user_id)) == 1
    assert all(total == 10 for total in results)


def test_different_sessions_accumulate_points():
    repo = MockScoreRepository()
    first = make_record()

    second = first.model_copy(
        update={
            "id": "session_concurrent_002",
            "game_session_id": "session_concurrent_002",
        }
    )

    repo.save_game(first)
    total = repo.save_game(second)

    assert total == 20
    assert len(repo.get_history(first.user_id)) == 2


def test_duplicate_session_keeps_original_record():
    repo = MockScoreRepository()
    original = make_record()

    duplicate = original.model_copy(
        update={
            "attempts": 1,
            "points": 50,
        }
    )

    repo.save_game(original)
    repo.save_game(duplicate)

    saved = repo.get_game_by_session(
        original.user_id,
        original.game_session_id,
    )

    assert saved is not None
    assert saved.attempts == 2
    assert saved.points == 10
    assert repo.get_user_total(original.user_id) == 10
