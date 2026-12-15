"""Memory-light version of the fingerprint database.

The original database.pkl is a dict with ~420,000 Python tuple keys, which needs
about 170 MB of RAM. This stores the same data in three numpy arrays (~10 MB)
and finds matches with binary search.

Build the file once with:   python compact_db.py
"""
import numpy as np

_SHIFT_F1, _SHIFT_F2 = 40, 20
_LIMIT = 1 << 20


class CompactDB:
    def __init__(self, keys, songs, times, names):
        self.keys, self.songs, self.times, self.names = keys, songs, times, names


def _pack(f1, f2, dt):
    return (f1.astype(np.int64) << _SHIFT_F1) | (f2.astype(np.int64) << _SHIFT_F2) | dt.astype(np.int64)


def build_compact(db, path="database_compact.npz"):
    names = sorted({s for v in db.values() for s, _ in v})
    idx = {n: i for i, n in enumerate(names)}
    f1, f2, dt, sid, tm = [], [], [], [], []
    for (a, b, c), matches in db.items():
        for s, t in matches:
            f1.append(a); f2.append(b); dt.append(c); sid.append(idx[s]); tm.append(t)
    keys = _pack(np.array(f1), np.array(f2), np.array(dt))
    order = np.argsort(keys, kind="stable")
    np.savez_compressed(
        path,
        keys=keys[order],
        songs=np.array(sid, dtype=np.int16)[order],
        times=np.array(tm, dtype=np.int32)[order],
        names=np.array(names),
    )


def load_compact_db(path="database_compact.npz"):
    z = np.load(path)
    return CompactDB(z["keys"], z["songs"], z["times"], [str(n) for n in z["names"]])


def song_identifier(query_hashes, cdb):
    """Same inputs/outputs as fingerprint_engine.song_identifier, but uses CompactDB."""
    if len(query_hashes) == 0:
        return None, None
    q = np.array([(k[0], k[1], k[2], t) for k, t in query_hashes], dtype=np.int64)
    ok = (q[:, 0] < _LIMIT) & (q[:, 1] < _LIMIT) & (q[:, 2] < _LIMIT)
    q = q[ok]
    if len(q) == 0:
        return None, None
    qkeys = (q[:, 0] << _SHIFT_F1) | (q[:, 1] << _SHIFT_F2) | q[:, 2]
    qtimes = q[:, 3]

    left = np.searchsorted(cdb.keys, qkeys, side="left")
    right = np.searchsorted(cdb.keys, qkeys, side="right")
    counts = right - left
    total = int(counts.sum())
    if total == 0:
        print("No match found")
        return None, None

    q_idx = np.repeat(np.arange(len(qkeys)), counts)
    first = np.cumsum(counts) - counts
    db_idx = np.repeat(left, counts) + (np.arange(total) - np.repeat(first, counts))

    offsets = cdb.times[db_idx].astype(np.int64) - qtimes[q_idx]
    code = (cdb.songs[db_idx].astype(np.int64) << 32) + (offsets + (1 << 31))
    uniq, cnt = np.unique(code, return_counts=True)

    offset_count = {}
    for u, c in zip(uniq.tolist(), cnt.tolist()):
        offset_count[(cdb.names[u >> 32], (u & 0xFFFFFFFF) - (1 << 31))] = c

    best = max(offset_count, key=offset_count.get)
    if offset_count[best] < 10:
        print("Unable to identify song")
        return None, offset_count
    print("Matched Song:", best[0])
    print("Match Count:", offset_count[best])
    return best[0], offset_count


if __name__ == "__main__":
    import pickle
    with open("database.pkl", "rb") as f:
        build_compact(pickle.load(f))
    print("Saved database_compact.npz")
