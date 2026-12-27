from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "assets" / "references"
REF.mkdir(parents=True, exist_ok=True)

BASE = (
    "https://www.xinhuanet.com/photo/20250927/"
    "912ef4a3a20242e9976e83ffaff456f1/"
    "20250927912ef4a3a20242e9976e83ffaff456f1_"
)

SOURCES = {
    "station_aerial_oblique.jpg":
        BASE + "20250927961c71ab4b0045aebc5d7ca0888235c5.jpg",
    "station_ground_front.jpg":
        BASE + "202509277358f9f63444426582aa13b2c7a1c0e8.jpg",
    "station_aerial_front.jpg":
        BASE + "20250927c29edf25eb2b4a0f85e2a37fea35b64e.jpg",
    "station_ground_extra.jpg":
        BASE + "202509277382dbc1176e46e79b7524235f8396e8.jpg",
    "liaoning_equipment_2024.pdf":
        "https://jtt.ln.gov.cn/jtt/xw/bmwj/"
        "2024042808380250155/2024042808375433963.pdf",
}


def validate(path):
    if not path.exists():
        return False
    with path.open("rb") as f:
        header = f.read(16)
    if path.suffix == ".jpg":
        return header.startswith(b"\xff\xd8\xff")
    if path.suffix == ".pdf":
        return header.startswith(b"%PDF-")
    return False


def download(item):
    name, url = item
    target = REF / name
    temporary = target.with_suffix(target.suffix + ".part")

    result = {
        "name": name,
        "url": url,
        "path": str(target.relative_to(ROOT)),
    }

    if not validate(target):
        proc = subprocess.run(
            [
                "curl", "-fL", "--silent", "--show-error",
                "--connect-timeout", "12",
                "--max-time", "90",
                "--retry", "1",
                "--user-agent", "Mozilla/5.0",
                "-o", str(temporary), url
            ],
            capture_output=True,
            text=True,
        )

        if proc.returncode != 0:
            temporary.unlink(missing_ok=True)
            result.update(
                status="failed",
                error=proc.stderr[-1000:]
            )
            return result

        temporary.replace(target)

    if not validate(target):
        result.update(
            status="failed",
            error="Invalid JPEG or PDF signature"
        )
        return result

    digest = hashlib.sha256()

    with target.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            digest.update(chunk)

    result.update(
        status="ok",
        size=target.stat().st_size,
        sha256=digest.hexdigest(),
    )

    return result


with ThreadPoolExecutor(max_workers=3) as executor:
    results = list(executor.map(download, SOURCES.items()))

manifest = REF / "manifest.json"

manifest.write_text(
    json.dumps(results, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

print(manifest.read_text(encoding="utf-8"))

pdf = REF / "liaoning_equipment_2024.pdf"

if validate(pdf) and shutil.which("pdftotext"):
    subprocess.run(
        [
            "pdftotext", "-layout",
            str(pdf),
            str(REF / "liaoning_equipment_2024.txt")
        ],
        check=False,
    )

print("\nREFERENCE PREPARATION FINISHED")
print("Manifest:", manifest)
print("Successful:", sum(r["status"] == "ok" for r in results))
print("Failed:", sum(r["status"] != "ok" for r in results))
