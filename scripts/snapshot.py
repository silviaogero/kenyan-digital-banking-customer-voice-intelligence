"""Freeze, fingerprint and verify the review data so everyone works from the same reviews.

Google Play keeps changing (new, edited and deleted reviews), so a fresh scrape is never the
same twice. The project therefore works from one frozen snapshot, collected on 13 Nov 2026.

    python -m scripts.snapshot create    # team only: freeze the data and write the manifest
    python -m scripts.snapshot verify    # anyone: check the data matches the manifest
    python -m scripts.snapshot restore   # anyone: unpack the shared snapshot into data/processed/

What is shared
    data/snapshot/reviews_snapshot_2026-11-13.csv.gz   the masked review file (no reviewer names or
                                                        profile images, contact details masked)
    data/snapshot/MANIFEST.json                         the fingerprints and counts

What stays private
    data/raw/kenyan_banking_reviews_3banks_raw.csv      contains userName and userImage. Only its
                                                        fingerprint is recorded, so the team can
                                                        check their copy without sharing it.

A fingerprint is a short code computed from the data. If one review changes, the code changes.
The CSV fingerprint is computed from the reviews themselves (not the file bytes), so it does not
change when a file is saved with different line endings on Windows or Mac.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT_DIR = PROJECT_ROOT / "data" / "snapshot"
MANIFEST = SNAPSHOT_DIR / "MANIFEST.json"

COLLECTED_ON = "2026-11-13"
SHARED_NAME = f"reviews_snapshot_{COLLECTED_ON}.csv.gz"
SHARED_FILE = SNAPSHOT_DIR / SHARED_NAME
PROCESSED = PROJECT_ROOT / "data" / "processed" / "kenyan_banking_reviews_processed.csv"
RAW = PROJECT_ROOT / "data" / "raw" / "kenyan_banking_reviews_3banks_raw.csv"

# Other inputs the results depend on. Recorded when present; a missing optional file is only a note.
OPTIONAL_FILES = [
    "data/labelled/kenyan_banking_reviews_annotation_reconciled.xlsx",
    "data/labelled/test_review_ids.csv",
]


def sha256_bytes(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_reviews(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False)


def content_fingerprint(df: pd.DataFrame) -> str:
    """Hash of every review (id, text, rating, date, app), independent of file format and row order."""
    cols = [c for c in ("reviewId", "content", "score", "at", "app_name") if c in df.columns]
    rows = sorted("\x1f".join(str(v) for v in row) for row in df[cols].itertuples(index=False, name=None))
    digest = hashlib.sha256()
    for row in rows:
        digest.update(row.encode("utf-8"))
        digest.update(b"\x1e")
    return digest.hexdigest()


def describe_reviews(df: pd.DataFrame) -> dict:
    return {
        "rows": int(len(df)),
        "columns": list(df.columns),
        "reviews_per_app": {k: int(v) for k, v in df["app_name"].value_counts().sort_index().items()},
        "first_review": str(df["at"].min()),
        "last_review": str(df["at"].max()),
        "content_fingerprint_sha256": content_fingerprint(df),
    }


def create() -> int:
    if not PROCESSED.exists():
        print(f"Cannot create: {PROCESSED} not found. Run notebook 04 first.")
        return 1
    SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    df = read_reviews(PROCESSED)
    for forbidden in ("userName", "userImage"):
        if forbidden in df.columns:
            print(f"Refusing to share: the file still has a {forbidden} column.")
            return 1
    # Compress without a timestamp so the same data always gives the same file.
    with open(PROCESSED, "rb") as src, open(SHARED_FILE, "wb") as raw_out:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw_out, mtime=0, compresslevel=9) as gz:
            shutil.copyfileobj(src, gz)
    manifest = {
        "project": "Sauti Insights - Kenyan Digital Banking Customer Voice Intelligence",
        "collected_on": COLLECTED_ON,
        "source": "Google Play, lang=en, country=ke, newest first, reviews from 2025-01-01 requested",
        "note": "Masked review file. Reviewer names and profile images are not included.",
        "shared_snapshot": {"file": f"data/snapshot/{SHARED_NAME}",
                            "file_sha256": sha256_bytes(SHARED_FILE),
                            **describe_reviews(df)},
        "private_raw": None,
        "optional_files": {},
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    if RAW.exists():
        raw = read_reviews(RAW)
        manifest["private_raw"] = {"file": "data/raw/kenyan_banking_reviews_3banks_raw.csv",
                                   "file_sha256": sha256_bytes(RAW),
                                   "rows": int(len(raw)),
                                   "content_fingerprint_sha256": content_fingerprint(raw)}
    for rel in OPTIONAL_FILES:
        path = PROJECT_ROOT / rel
        if path.exists():
            manifest["optional_files"][rel] = {"file_sha256": sha256_bytes(path)}
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    snap = manifest["shared_snapshot"]
    print(f"Snapshot written: {SHARED_FILE.relative_to(PROJECT_ROOT)} ({SHARED_FILE.stat().st_size / 1e6:.1f} MB)")
    print(f"Manifest written: {MANIFEST.relative_to(PROJECT_ROOT)}")
    print(f"  {snap['rows']:,} reviews, {snap['first_review']} to {snap['last_review']}")
    print(f"  fingerprint {snap['content_fingerprint_sha256'][:16]}...")
    return 0


def load_manifest() -> dict | None:
    if not MANIFEST.exists():
        print(f"No manifest at {MANIFEST}. Pull the repository again.")
        return None
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def verify() -> int:
    manifest = load_manifest()
    if manifest is None:
        return 1
    ok = True

    def check(label: str, passed: bool, detail: str = "") -> None:
        nonlocal ok
        ok = ok and passed
        print(f"  [{'OK' if passed else 'FAIL'}] {label}{(' - ' + detail) if detail and not passed else ''}")

    snap = manifest["shared_snapshot"]
    print(f"Snapshot collected on {manifest['collected_on']}")
    if SHARED_FILE.exists():
        check("shared snapshot file unchanged", sha256_bytes(SHARED_FILE) == snap["file_sha256"],
              "the shared file differs from the manifest")
    else:
        check("shared snapshot file present", False, f"{SHARED_FILE.relative_to(PROJECT_ROOT)} is missing")

    if PROCESSED.exists():
        df = read_reviews(PROCESSED)
        now = describe_reviews(df)
        check("processed file has the same number of reviews", now["rows"] == snap["rows"],
              f"{now['rows']:,} rows, expected {snap['rows']:,}")
        check("processed file has the same reviews per app", now["reviews_per_app"] == snap["reviews_per_app"])
        check("processed file has the same reviews (fingerprint)",
              now["content_fingerprint_sha256"] == snap["content_fingerprint_sha256"],
              "the reviews differ from the snapshot. Run: python -m scripts.snapshot restore")
    else:
        print("  [--] data/processed file not built yet. Run: python -m scripts.snapshot restore")

    if manifest.get("private_raw") and RAW.exists():
        raw = read_reviews(RAW)
        check("private raw file matches the team copy",
              content_fingerprint(raw) == manifest["private_raw"]["content_fingerprint_sha256"],
              "your raw file is not the 13 Nov 2026 extract")
    elif manifest.get("private_raw"):
        print("  [--] private raw file not present (expected for anyone outside the team)")

    for rel, info in manifest.get("optional_files", {}).items():
        path = PROJECT_ROOT / rel
        if path.exists():
            check(f"{rel} unchanged", sha256_bytes(path) == info["file_sha256"], "file differs from the manifest")
        else:
            print(f"  [--] {rel} not present")

    print("\nAll checks passed." if ok else "\nSome checks FAILED. Results may not match the report.")
    return 0 if ok else 1


def restore() -> int:
    manifest = load_manifest()
    if manifest is None:
        return 1
    snap = manifest["shared_snapshot"]
    if not SHARED_FILE.exists():
        print(f"{SHARED_FILE} is missing. Pull the repository again.")
        return 1
    if sha256_bytes(SHARED_FILE) != snap["file_sha256"]:
        print("The snapshot file is damaged or changed. Not restoring.")
        return 1
    PROCESSED.parent.mkdir(parents=True, exist_ok=True)
    if PROCESSED.exists():
        if content_fingerprint(read_reviews(PROCESSED)) == snap["content_fingerprint_sha256"]:
            print("data/processed already matches the snapshot. Nothing to do.")
            return 0
        backup = PROCESSED.with_suffix(".csv.bak")
        shutil.copyfile(PROCESSED, backup)
        print(f"Existing file differed. Saved a copy as {backup.name}")
    with gzip.open(SHARED_FILE, "rb") as src, open(PROCESSED, "wb") as out:
        shutil.copyfileobj(src, out)
    print(f"Restored {PROCESSED.relative_to(PROJECT_ROOT)}")
    return verify()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["create", "verify", "restore"])
    args = parser.parse_args()
    return {"create": create, "verify": verify, "restore": restore}[args.command]()


if __name__ == "__main__":
    sys.exit(main())
