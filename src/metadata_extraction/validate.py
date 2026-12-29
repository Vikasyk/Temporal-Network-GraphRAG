import csv
import re
from collections import Counter

import pandas as pd

from scripts.download_dataset import FIELDS

COUNTS = ["Time", "Duration", "SrcPackets", "DstPackets", "SrcBytes", "DstBytes", "Protocol"]


def validate(path, filename, header=False):
    missing, invalid = Counter(), Counter()
    accepted, rejected, raw = [], [], []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        if header:
            next(stream)
        for pos, line in enumerate(stream, 1 + int(header)):
            try:
                fields = next(csv.reader([line], strict=True))
            except csv.Error:
                fields = []
            record = dict(zip(FIELDS, fields))
            record.update(SourceFile=filename, RecordPosition=pos, FlowID=f"LANL2017:{filename}:{pos}")
            raw.append(record.copy())
            reasons = []
            if len(fields) != len(FIELDS):
                reasons.append("wrong field count")
            for key in FIELDS:
                value = record.get(key, "").strip()
                if not value:
                    missing[key] += 1
                    reasons.append(f"missing {key}")
                    continue
                ok = True
                if key in COUNTS:
                    ceiling = {"Protocol": 255, "Time": 253402300799}.get(key, 2**63 - 1)
                    ok = len(value) <= 19 and value.isascii() and value.isdecimal() and int(value) <= ceiling
                    if ok:
                        record[key] = int(value)
                elif key.endswith("Port"):
                    ok = bool(re.fullmatch(r"Port[0-9]+", value)) or (
                        bool(re.fullmatch("[0-9]{1,5}", value)) and int(value) <= 65535)
                else:
                    ok = value.isprintable() and value == record[key]
                if not ok:
                    invalid[key] += 1
                    reasons.append(f"invalid {key}")
            if reasons:
                rejected.append({"RecordPosition": pos, "Reason": " | ".join(reasons)})
            else:
                accepted.append(record)
    sample = pd.DataFrame(raw).reindex(columns=FIELDS + ["SourceFile", "RecordPosition", "FlowID"])
    report = dict(rows=len(raw), columns=len(FIELDS), accepted=len(accepted), rejected=len(rejected),
                  potential_duplicates=int(sample.duplicated(FIELDS).sum()),
                  missing={k: missing[k] for k in FIELDS}, invalid={k: invalid[k] for k in FIELDS})
    return sample, pd.DataFrame(accepted), pd.DataFrame(rejected, columns=["RecordPosition", "Reason"]), report
