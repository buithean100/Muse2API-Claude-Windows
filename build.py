"""Build the portable installer from reviewed files only."""
import base64
import hashlib
import io
from pathlib import Path
import zipfile

root = Path(__file__).resolve().parent
payload = (root / "payload").resolve()
names = (root / "manifest.txt").read_text(encoding="utf8").splitlines()
if names != sorted(set(names)):
    raise ValueError("Manifest must be sorted and unique")
stream = io.BytesIO()
with zipfile.ZipFile(stream, "w") as archive:
    for name in names:
        path = (payload / name).resolve(strict=True)
        if path.relative_to(payload).as_posix() != name or path.name.lower() == ".env":
            raise ValueError(name)
        info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
        info.create_system = 3
        archive.writestr(info, path.read_bytes(), zipfile.ZIP_DEFLATED, 9)
raw = stream.getvalue()
encoded = base64.b64encode(raw).decode("ascii")
launcher = (root / "launcher.cmd.in").read_text(encoding="utf8").rstrip()
bootstrap = (root / "bootstrap.ps1.in").read_text(encoding="utf8").strip()
assert bootstrap.count("__PAYLOAD_SHA256__") == 1
bootstrap = bootstrap.replace("__PAYLOAD_SHA256__", hashlib.sha256(raw).hexdigest())
lines = [launcher, "::MUSE_INIT", bootstrap, "::MUSE_PAYLOAD"]
lines.extend(encoded[i:i+120] for i in range(0, len(encoded), 120))
out = root / "dist"
out.mkdir(exist_ok=True)
bat = out / "Muse2API_FIX_PYTHON_VERIFY_Claude_Win11.bat"
bat.write_bytes(("\n".join(lines)+"\n").replace("\n", "\r\n").encode("utf8"))
digest = hashlib.sha256(bat.read_bytes()).hexdigest()
(out / "SHA256SUMS.txt").write_bytes(f"{digest}  {bat.name}\n".encode())
print(digest, bat.name)
