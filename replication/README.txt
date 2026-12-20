ExampleLens | Replication materials for peer review

Extract this archive to a short local path. The three folders contain independent snapshots. Keep them separate. Use Python 3.12.10, NumPy 2.2.6 and pandas 2.2.3. Run the commands below from the directory containing this file. The checks read local data without downloading target packages. Keep assertions enabled. Each study README provides details about the original environment. Archive checksums are listed in SHA256SUMS.txt.

Studies A, B and C | Calendar, statistics and rounding
    python -B ABC/v11/verify_release.py
    python -B ABC/v11/verify_release.py --full
    Read ABC/v11/README.md. The full check recomputes analyses and can take longer than the basic checks.

Studies D and E | Text and emoji transfer
    python -B DE/v11/transfer_text/verify_text.py
    Read DE/v11/transfer_text/README.md.

Section 6 | Independent segmentation and studies F and G
    python -B UFG/v12/verify12.py
    python -B UFG/v12/verify12.py --full
    Read UFG/v12/README.md. See evidence.csv and repair-robustness.csv in UFG/v12. The 936 occurrences are grouped in 18 historical transitions and 15 provisional groups. The population of all defects is unknown.

The archives include earlier modules needed by each study. Their contents differ by design. Use a fresh copy for regeneration. Some compressed outputs can differ across platform or library versions. The archive excludes the manuscript and personal contact information. Original third-party licenses and notices are retained where provided. Public project history is available at https://github.com/RoyInnoFission/ExampleLens
