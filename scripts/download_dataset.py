"""Acquire only complete records from a bounded, authorized source."""
import argparse
import bz2
import datetime as dt
import html
import os
import re
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

from src.common import RAW, STAT, CFG, digest, save

SITE = "https://csr.lanl.gov/data/2017/"
FIELDS = "Time Duration SrcDevice DstDevice Protocol SrcPort DstPort SrcPackets DstPackets SrcBytes DstBytes".split()


def prefix(stream, count, limit):
    """Bound compressed reads, including when a server ignores Range."""
    dec = bz2.BZ2Decompressor()
    result = bytearray()
    read = lines = 0
    while lines < count + 1 and not dec.eof:
        block = stream.read(min(65536, limit - read)) if dec.needs_input else b""
        if dec.needs_input and not block:
            break
        read += len(block)
        chunk = dec.decompress(block, max_length=1024**2)
        result.extend(chunk)
        lines += chunk.count(b"\n")
        if len(result) > count * 512 + 2**21:
            raise ValueError("Unexpected expansion or missing line breaks")
    rows = result.splitlines(keepends=True)
    if rows and not dec.eof and not rows[-1].endswith(b"\n"):
        rows.pop()
    header = bool(rows and rows[0].decode("utf-8-sig").strip().replace(" ", "").split(",") == FIELDS)
    if len(rows) < count + header:
        raise ValueError("Too few complete records. Check file or prefix cap.")
    return b"".join(rows[:count + header]), read, header


def acquire(n, local=None, public=False, page=None):
    if n < 1:
        raise ValueError("Positive record count required")
    info = dict(dataset="LANL Unified Host and Network Dataset (2017)", source=SITE,
                retrieved_utc=dt.datetime.now(dt.timezone.utc).isoformat(), requested=n,
                archive_bytes=None, full_uncompressed_bytes=None, columns=FIELDS)
    if public:
        if page:
            content = page.read_bytes()
        else:
            with urllib.request.urlopen(SITE, timeout=30) as response:
                content = response.read(512000)
        section = content.decode().split('id="network-event-data"')[1].split('id="host-event-data"')[0]
        block = re.search(r"<pre><code>(.*?)</code></pre>", section, re.S)
        lines = html.unescape(block[1]).strip().splitlines()[:n]
        data = ("\n".join(lines) + "\n").encode()
        info.update(filename="2017/network-event-data#example", records=len(lines), header=False,
                    strategy="LANL documentation example, positions within example only",
                    sample_kind="example", page_sha256=__import__("hashlib").sha256(content).hexdigest())
    else:
        cap = CFG["max_prefix_mib"] * 1024**2
        if local:
            name = local.name
            info["archive_bytes"] = local.stat().st_size
            stream = local.open("rb")
        else:
            url = os.environ.get("LANL_FILE_URL", "")
            parsed = urlsplit(url)
            name = Path(parsed.path).name
            if parsed.scheme != "https" or parsed.netloc != "csr.lanl.gov" or not re.fullmatch(r"netflow_day-\d\d\.bz2", name):
                raise SystemExit("Set LANL_FILE_URL to a registered LANL daily URL or use --local or --example")
            request = urllib.request.Request(url, headers={"Range": f"bytes=0-{cap-1}"})
            stream = urllib.request.urlopen(request, timeout=45)
            size = stream.headers.get("Content-Range", "").split("/")[-1] if stream.status == 206 else stream.headers.get("Content-Length")
            info["archive_bytes"] = int(size) if size and size.isdigit() else None
        with stream:
            data, used, header = prefix(stream, n, cap)
        info.update(filename=name, records=n, header=header, compressed_bytes_read=used,
                    sample_kind="archive", strategy="First N data lines in original order")
    import hashlib
    path = RAW / (hashlib.sha256(data).hexdigest()[:16] + ".csv")
    path.write_bytes(data)
    info.update(raw=path.name, sample_bytes=len(data), sample_sha256=digest(path))
    save(STAT / "dataset_manifest.json", info)
    print(info)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--records", type=int, default=CFG["records"])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--local", type=Path)
    group.add_argument("--example", action="store_true")
    group.add_argument("--page", type=Path)
    args = parser.parse_args()
    acquire(args.records, args.local, args.example or args.page is not None, args.page)
