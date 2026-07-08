# Re-fetch all raw corpus sources into data/raw/ (run from project-moenjodaro/)
# These are gitignored in the repo; this script restores them byte-identically enough
# for the parsers in scripts/ to re-run.
$ErrorActionPreference = "Continue"
Set-Location (Join-Path $PSScriptRoot "..\data\raw")

$repos = @(
  "https://github.com/yajnadevam/indus-website",
  "https://github.com/DM-BiCLab/Deep-Learning-in-Archiving-Indus-Script-and-Motif-Information",
  "https://github.com/oohalakkadi/ivc2tyc",
  "https://github.com/mayig/indus-valley-script-corpus",
  "https://github.com/varundataquest/Indus-Valley-Text-Analysis",
  "https://github.com/ramnerd/IVC_script_decoded",
  "https://github.com/agnelsh/ivc_script",
  "https://github.com/yajnadevam/lipi",
  "https://github.com/yajnadevam/SSC"
)
foreach ($r in $repos) { git clone --depth 1 $r }

# Zenodo: ivc2tyc release archive (115MB)
New-Item -ItemType Directory -Force zenodo_21158710 | Out-Null
curl.exe -L -o zenodo_21158710\ivc2tyc-v1.0.0.zip "https://zenodo.org/api/records/21158710/files-archive"

# Kaggle Im-417-150 (417 Indus sign classes x 150 images) — needs Kaggle account for API;
# the small distribution zip is committed in-repo at kaggle_im417_150/im-417-150.zip.
# Full page: https://www.kaggle.com/datasets/storesource/im-417-150

# Archive.org: Mahadevan 1977 OCR fulltext (the scanned PDF is ~large; OCR txt suffices for grep)
New-Item -ItemType Directory -Force mahadevan | Out-Null
curl.exe -L -o mahadevan\M77_djvu.txt "https://archive.org/download/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/The%20Indus%20Script.%20Text%2C%20Concordance%20and%20Tables%20-Iravathan%20Mahadevan_djvu.txt"
