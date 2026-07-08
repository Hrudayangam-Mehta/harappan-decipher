# ACCESS BLOCKED: DM-BiCLab full image datasets (dmbiclab)

- Repo: https://github.com/DM-BiCLab/Deep-Learning-in-Archiving-Indus-Script-and-Motif-Information
- Context: JCAA 2025 paper on deep learning for archiving Indus script graphemes
  (ASR-net / grapheme identification) and seal motifs (MI-net / motif identification);
  NEH award PR-290075-23.
- What is missing: the labeled training/validation/test image datasets themselves.
  Executed notebook outputs prove they exist (mobileNet.ipynb: 'Found 671 images
  belonging to 31 classes' train, 'Found 162 images belonging to 31 classes' val;
  Cross_Validation.ipynb trains on a substantially larger combined set), but the repo
  ships only 3 sample images (one seal, one grapheme crop, one swastik motif crop).
- Why blocked: README.md 'Data' section states: "The full data sets may be obtained
  from authors upon request."
- How a human can obtain it: contact the DM-BiCLab authors (GitHub org DM-BiCLab)
  / the JCAA 2025 paper's corresponding author and request the grapheme and motif
  image datasets.
- Known label sets (extracted to data/processed/sidecar_dmbiclab_signs.csv):
  39 Mahadevan-1977 sign classes + 'Other' (MA.py); 29 unique undocumented hex-style
  grapheme codes incl. 'Other' (mobileNet.ipynb); 11 motif classes (MI.py).
- Repo license: CC0-1.0 (repo LICENSE file; applies to repo contents incl. sample images). License of the withheld image datasets: unknown.
