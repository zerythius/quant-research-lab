"""Phase 4D integrity verifier. No holdout reader, inference or unlock command."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tomllib
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
DIR = Path("research/Q001-gotobi/phase-4d")
MANIFEST = DIR/"MANIFEST.json"
RECEIPT = DIR/"SHA256SUMS"
BUNDLES = (
    "USDJPY-M1-2024-03-JST.zip",
    "Q001_USDJPY_M1_2020-2024_JST_v1.0.0.zip",
    "Q001_Phase3B_Baseline_2020-2024_v1.0.0.zip",
    "Q001_Phase4_Statistical_Validation_2020-2024_v1.0.0.zip",
    "Q001_Phase4B_Stress_Test_2020-2024_v1.0.0.zip",
    "Q001_Phase4C_Regime_Calendar_Rolling_2020-2024_v1.0.0.zip",
)
ZIP_PINS = (
    "8819cf632bcf0c5e0bccf778917c9c8a0a758daf0dae76c8391ae21ad86b7207",
    "091874d4a7cb54952d246f33775e020e9905d09fce3a1e175643d19c9e484d05",
    "ff76262782bdb5d4e1b60b33cbfbfb85df12ed61d3f3d80a9123f8bd11da4525",
    "ccf9c0838c7aec7025138231d762d4fc846ad08ced94bcda878ae05901d7d31e",
    "ebf9fdec206df376ea4c63bc2728caab89a71f033323d37cd900739381bd9921",
    "eb2aa2058263de4ea06f7c86f4bdf489b42a37aed7aecd94b98ee1974fb6a456",
)
REPORTS = ("2024-03", "v1.0.0", "phase-3b", "phase-4", "phase-4b", "phase-4c")
ALLOWED_SUFFIX = {".py", ".toml", ".csv", ".md", ".yml", ".txt", ".json"}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def checked_path(root, name):
    p = Path(name)
    if p.is_absolute() or ".." in p.parts or not p.parts:
        raise PermissionError("Unsafe path")
    current = root
    for part in p.parts:
        current = current/part
        if current.is_symlink():
            raise PermissionError("Symlinks forbidden")
    return current


def repo_path(name):
    p = Path(name)
    allowed = p.parts and (len(p.parts)==1 or p.parts[0] in
                           {".github","data","papers","reports","research","src","tests"})
    if (not allowed or (p.suffix not in ALLOWED_SUFFIX and p.name not in
                        {"SHA256SUMS",".gitkeep",".gitignore"})
            or any(t in name.lower() for t in ("vault", "holdout", "2025", "2026", "phase5", "phase-5"))):
        raise PermissionError("Outside Phase 4D file scope")
    return checked_path(ROOT, name)


def bundle_hashes(folder, name):
    if name not in BUNDLES:
        raise PermissionError("Outside frozen allowlist")
    if any(t in str(folder).lower() for t in ("vault", "holdout", "2025", "2026")):
        raise PermissionError("Forbidden bundle location")
    if folder.is_symlink():
        raise PermissionError("Symlink bundle folder")
    p = checked_path(folder, name)
    with p.open("rb") as f:
        archive = hashlib.file_digest(f,"sha256").hexdigest()
    require(archive==ZIP_PINS[BUNDLES.index(name)], "Unexpected source ZIP")
    with ZipFile(p) as z:
        files = sorted(z.namelist())
        require(len(files)==len(set(files)), "Duplicate member")
        for member in files:
            if any(t in member.lower() for t in ("holdout","vault","2025","2026","..")):
                raise PermissionError("Forbidden member")
        hashes = {f:sha(z.read(f)) for f in files}
        report = REPORTS[BUNDLES.index(name)]
        if report != "2024-03":
            sums = repo_path(f"reports/Q001/{report}/SHA256SUMS").read_bytes()
            require(hashes["SHA256SUMS"]==sha(sums), "Different upstream manifest")
            for line in sums.decode().splitlines():
                h,f = line.split()
                require(hashes[f]==h, "Upstream mismatch: "+f)
    return dict(sha256=archive, members=hashes)


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT,text=True).strip()


def tracked():
    return sorted(set(git("ls-files","-z").strip("\0").split("\0"))
                  - {str(MANIFEST), str(RECEIPT)})


def policy():
    cfg = tomllib.loads(repo_path(str(DIR/"LOCK.toml")).read_text())
    require(cfg["holdout"]=="LOCKED" and cfg["phase5_authorized"] is False and
            cfg["interim_looks"]==0 and cfg["filters"]==[], "Holdout must stay closed")
    for filename, key in (("PROTOCOL.md","original_protocol_sha256"),
                          ("config.toml","original_config_sha256")):
        require(sha(repo_path(str(DIR.parent/filename)).read_bytes())==cfg[key],
                "Baseline changed")
    return cfg


def snapshot(commit, tree, folder):
    cfg = policy()
    files = {f:sha(repo_path(f).read_bytes()) for f in tracked()}
    bundles = {f:bundle_hashes(folder, f) for f in BUNDLES}
    require(bundles[BUNDLES[1]]["members"][BUNDLES[1][:-4]+".parquet"]==cfg["parquet_sha256"],
            "Research data drift")
    return dict(study="Q001", registration=cfg["registration"], status="LOCKED",
                source_commit=commit, source_tree=tree, phase5_authorized=False,
                repository_sha256=files, research_bundles=bundles,
                excluded_self=[str(MANIFEST), str(RECEIPT)])


def check(folder=None):
    policy()
    raw = checked_path(ROOT,MANIFEST).read_bytes()
    require(checked_path(ROOT,RECEIPT).read_text()==sha(raw)+"  MANIFEST.json\n", "Manifest digest mismatch")
    doc = json.loads(raw)
    require(doc["status"]=="LOCKED" and doc["phase5_authorized"] is False, "Invalid lock")
    require(sorted(doc["repository_sha256"])==tracked(), "Tracked inventory changed")
    require(set(doc["research_bundles"])==set(BUNDLES), "Wrong bundle list")
    for name,h in doc["repository_sha256"].items():
        require(sha(repo_path(name).read_bytes())==h,"Drift: "+name)
    if folder is not None:
        for name in BUNDLES:
            require(bundle_hashes(folder,name)==doc["research_bundles"][name],"Drift: "+name)
    print("LOCKED | tracked files",len(tracked()),"| verified research packages",
          0 if folder is None else len(BUNDLES),"| manifest",sha(raw))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--bundles",type=Path,help="Directory of six explicitly named research ZIPs")
    check(parser.parse_args().bundles)
