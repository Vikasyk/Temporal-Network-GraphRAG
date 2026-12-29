from src.common import RAW, DATA, STAT, manifest, digest, save
from src.metadata_extraction.validate import validate


def main():
    info = manifest()
    path = RAW / info["raw"]
    if digest(path) != info["sample_sha256"]:
        raise ValueError("Raw sample checksum mismatch")
    raw, valid, rejects, quality = validate(path, info["filename"], info["header"])
    assert len(raw) == info["records"] == len(valid) + len(rejects)
    raw.to_parquet(DATA / "network_sample.parquet", index=False)
    rejects.to_csv(STAT / "rejected_records.csv", index=False)
    save(STAT / "data_quality_report.json", quality)
    print(quality)
    if valid.empty:
        raise ValueError("No valid records")
    assert valid.FlowID.is_unique
    info.update(min_start=int(valid.Time.min()), max_start=int(valid.Time.max()),
                span_seconds=int(valid.Time.max() - valid.Time.min()),
                starts_sorted=bool(valid.Time.is_monotonic_increasing))
    valid.to_parquet(DATA / "available_metadata.parquet", index=False)
    save(STAT / "dataset_manifest.json", info)
    print(info)


if __name__ == "__main__":
    main()
