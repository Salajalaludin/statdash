from concurrent.futures import ThreadPoolExecutor
import uuid

import pandas as pd

from app.storage import SessionStore


def test_parallel_metadata_updates_are_atomic_and_do_not_lose_fields(tmp_path):
    store = SessionStore(tmp_path)
    session_id = str(uuid.uuid4())
    store.save(session_id, pd.DataFrame({"value": [1, 2]}), {"filename": "sample.csv"})

    def update(index: int) -> None:
        store.update(session_id, **{f"update_{index}": index})

    with ThreadPoolExecutor(max_workers=20) as executor:
        list(executor.map(update, range(200)))

    metadata = store.get_metadata(session_id)
    assert all(metadata[f"update_{index}"] == index for index in range(200))
    assert not list((tmp_path / session_id).glob("*.tmp"))
