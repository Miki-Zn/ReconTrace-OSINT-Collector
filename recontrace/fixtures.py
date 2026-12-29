"""Exact identifiers, no scan or arbitrary file import."""
from hashlib import sha256
from pathlib import Path
import stat

ROOT = Path(__file__).absolute().parents[1]
FOLDER = "tests/fixtures"
PACKAGED = Path(__file__).absolute().parent / "samples"
SAMPLES = PACKAGED if PACKAGED.is_dir() else ROOT / FOLDER
MAX_SAMPLE = 64 * 1024
DIGESTS = {
    "broken.pdf": "49d614015d971108065b6ec16adee348ad8cdff19da14bcc9d9332dafbc946eb",
    "card.jpg": "b6d54ead06a91b7d682257d9a6e00e944ce867bebbbcacda4dc5c5d3823e55c7",
    "clean.png": "f8b30d5f750724441876f97b1763d1951c0270738013d24e5fe2d2c8ccdb55c5",
    "note.pdf": "9c5752c9def5f2822ce05c802161c7d8cf1ba89a69278dbb20bc3bbb220eb386",
    "packet.pdf": "7979503b35c05b1744a9c9db8dfa165e438227c31eab27bee30258cc917029ac",
    "proof.tiff": "664652063339be800b2278cd63c8f383f706136a3bf9397ac098302c9e485a5c",
}
VALID = tuple(n for n in DIGESTS if n != "broken.pdf")


def redirected(path):
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 1024)


def sample(name):
    if name not in DIGESTS:
        raise ValueError("Unknown fixture")
    file = SAMPLES / name
    for part in (SAMPLES.parent, SAMPLES, file):
        if redirected(part):
            raise ValueError("Redirected fixture")
    if not file.is_file() or file.stat().st_size > MAX_SAMPLE:
        raise ValueError("Unexpected file")
    with file.open("rb") as src:
        body = src.read(MAX_SAMPLE + 1)
    if len(body) > MAX_SAMPLE or sha256(body).hexdigest() != DIGESTS[name]:
        raise ValueError("Fixture integrity check failed")
    return body
