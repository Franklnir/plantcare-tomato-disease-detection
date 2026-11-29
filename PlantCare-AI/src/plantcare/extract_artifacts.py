"""
PlantCare-AI Artifact Extractor and Submission Packager
Extracts plantcare_artifacts.tar.gz into PlantCare-AI/ workspace,
runs report generation and presentation generation,
and builds submission/manifest.json with SHA256 checksums.
"""

import os
import sys
import json
import hashlib
import tarfile
import shutil
from pathlib import Path

def compute_sha256(filepath: Path) -> str:
    sha = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            sha.update(chunk)
    return sha.hexdigest()

def extract_archive(tar_path: Path, base_dir: Path):
    print(f"Extracting {tar_path} into {base_dir}...")
    with tarfile.open(tar_path, "r:gz") as tar:
        for member in tar.getmembers():
            # Map tar internal paths to target directories
            if member.name.startswith("manifests/"):
                target = base_dir / "data" / member.name
            elif member.name.startswith("audit/"):
                target = base_dir / "data" / member.name
            elif member.name.startswith("results/"):
                target = base_dir / member.name
            elif member.name.startswith("release/"):
                rel_sub = member.name[len("release/"):]
                target = base_dir / "models" / "release" / rel_sub
            elif member.name.startswith("runs/"):
                target = base_dir / member.name
            else:
                target = base_dir / member.name
            
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                with tar.extractfile(member) as source, open(target, "wb") as dest:
                    shutil.copyfileobj(source, dest)
    print("[OK] Extraction complete.")

def package_submission(base_dir: Path):
    sub_dir = base_dir / "submission"
    sub_dir.mkdir(parents=True, exist_ok=True)

    # 1. Generate Report
    from plantcare.report_generator import build_academic_report, convert_docx_to_pdf
    report_docx = sub_dir / "Kelompok_01_TIF701_Laporan.docx"
    report_pdf = sub_dir / "Kelompok_01_TIF701_Laporan.pdf"
    print("Generating Academic Report (DOCX)...")
    build_academic_report(base_dir, report_docx)
    print("Converting Academic Report to PDF...")
    convert_docx_to_pdf(report_docx, report_pdf)

    # 2. Generate Presentation
    from plantcare.presentation_generator import build_presentation
    pres_pptx = sub_dir / "Kelompok_01_TIF701_Presentasi.pptx"
    print("Generating Presentation Deck (PPTX)...")
    build_presentation(base_dir, pres_pptx)

    # 3. Create Code Zip Bundle
    code_zip = sub_dir / "Kelompok_01_TIF701_Kode_Program.zip"
    print(f"Creating source code zip bundle: {code_zip}...")
    import zipfile
    with zipfile.ZipFile(code_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for folder in ["src", "configs", "docs", "tests", "notebooks"]:
            folder_path = base_dir / folder
            if folder_path.exists():
                for root, _, files in os.walk(folder_path):
                    for file in files:
                        if not file.endswith((".pyc", ".tar.gz", ".git")):
                            p = Path(root) / file
                            arcname = p.relative_to(base_dir)
                            z.write(p, arcname=str(arcname))
        for top_f in ["pyproject.toml", "requirements.txt", "README.md", "AGENTS.md"]:
            tp = base_dir / top_f
            if tp.exists():
                z.write(tp, arcname=top_f)

    # 4. Generate manifest.json
    manifest_entries = []
    deliverables = [
        ("report_pdf", report_pdf, "Laporan Lengkap Proyek Akhir TIF701 (Format PDF)"),
        ("report_docx", report_docx, "Laporan Lengkap Proyek Akhir TIF701 (Format Word DOCX)"),
        ("presentation_pptx", pres_pptx, "Slide Presentasi Sidang Proyek Akhir 12 Halaman (PPTX)"),
        ("code_bundle", code_zip, "Paket Kode Sumber Lengkap & Reproducible (ZIP)"),
    ]

    # Include release model if exists
    rel_model = base_dir / "models" / "release" / "model.keras"
    if rel_model.exists():
        deliverables.append(("release_model", rel_model, "Bobot Model Release Terlatih Keras v3"))

    for item_key, item_path, item_desc in deliverables:
        if item_path.exists():
            manifest_entries.append({
                "key": item_key,
                "filename": item_path.name,
                "description": item_desc,
                "size_bytes": item_path.stat().st_size,
                "size_mb": round(item_path.stat().st_size / (1024 * 1024), 2),
                "sha256": compute_sha256(item_path)
            })

    manifest_path = sub_dir / "manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump({
            "project": "PlantCare-AI",
            "course": "TIF701 Kecerdasan Buatan (Gasal 2026/2027)",
            "lecturer": "Donny Maulana, S.Kom., M.M.S.I.",
            "group": "Kelompok 1",
            "files": manifest_entries
        }, f, indent=2)

    print(f"[OK] Submission manifest created at {manifest_path}")

if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent.parent
    archive = base / "plantcare_artifacts.tar.gz"
    if archive.exists():
        extract_archive(archive, base)
    package_submission(base)
