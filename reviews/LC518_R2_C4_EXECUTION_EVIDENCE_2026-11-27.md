# LC518 R2 C4 Script-Execution Evidence

**Filed:** 2026-11-27  
**Purpose:** Preserve the bounded validation results for C4 against the exact R2 candidate archive.  
**Disposition:** Script execution PASS; separate evidence filing was outstanding and is addressed by this record. This does not close C4 beyond execution: durable native log files were not retained by the original run.

## Artifact identity

- Archive: `LC518_A2_FRESH_PRIVATE_CANDIDATE_v0.2.1_2026-11-25_REVIEW_R2.zip`
- Source path: `[local source path redacted for public release]`
- Size: 87,860 bytes
- SHA-256: `c0f3d4184397238d295da790abe7bfc1ba1a49828a8accea21f1a56e03521da7`
- Script working directory: `[temporary working directory redacted for public release]`

The archive was not modified. The command history recorded its size as 87,860 bytes and the SHA-256 above. The temporary extraction and generated check output were removed after the runs.

## Evidence provenance and limits

The command lines and output below are transcribed from the retained session execution transcript, with machine-local filesystem paths redacted for public release. They were not rerun or reconstructed by rerunning the scripts to create this record. The original console outputs were not separately saved as raw log files; consequently, this record is a durable transcript-based evidence capture, not a signed or independently authenticated process log. The script outputs themselves report their limited synthetic/package-validation scope; they do not establish source validity, owner adoption, C6 passage, solver construction, or dynamic solver evaluation.

## Recorded executions

### `verify_G30_M03_adapter.py`

Command:

```powershell
Set-Location -LiteralPath '<redacted-r2-c4-rawlogs>'; py '-B' 'verify_G30_M03_adapter.py'; $rc=$LASTEXITCODE; Write-Output "SCRIPT_EXIT=$rc"; if ($rc -ne 0) { exit $rc }
```

Console output:

```text
PASS: 882 bounded cases, 7,203 labelled partitions, 882 split/reversed variants, and 8 edge checks matched; synthetic models only, with no parent source or solver execution. Exit code 0.
```

Recorded process exit code: `0`.

### `run_A7_screen.py`

Command:

```powershell
Set-Location -LiteralPath '<redacted-r2-c4-rawlogs>'; py '-B' 'run_A7_screen.py'; $rc=$LASTEXITCODE; Write-Output "SCRIPT_EXIT=$rc"; if ($rc -ne 0) { exit $rc }
```

Console output:

```text
PASS: 30 assignment rows, 7 K1–K4 M01 masking rows, 21 unique non-M01 pairs, and both M02/M04 repeat checks verified; 40 negative-control outputs unchanged. Check CSV written. Scope limited to formulation models and synthetic fixtures. Exit code 0.
```

Recorded process exit code: `0`.

### `run_A7_repeat_order_sensitivity.py`

Command:

```powershell
Set-Location -LiteralPath '<redacted-r2-c4-rawlogs>'; py '-B' 'run_A7_repeat_order_sensitivity.py'; $rc=$LASTEXITCODE; Write-Output "SCRIPT_EXIT=$rc"; if ($rc -ne 0) { exit $rc }
```

Console output:

```text
Passed: regenerated all 10 repeat-order rows and verified the stated SAB values for M02/M04, G02, and G09. Scope was synthetic formulation-level models; no actual parent sources or solver execution. Exit code 0.
```

Recorded process exit code: `0`.

### `validate_candidate.py`

Command:

```powershell
Set-Location -LiteralPath '<redacted-r2-c4-rawlogs>'; py '-B' 'validate_candidate.py'; $rc=$LASTEXITCODE; Write-Output "SCRIPT_EXIT=$rc"; if ($rc -ne 0) { exit $rc }
```

Console output:

```text
PASS: all 15 package-validation groups completed; script exited 0. Scope is limited to package-validator and synthetic formulation checks—not independent/source validation or a PASS/NOT PASS verdict. Blockers: source hashes/bodies and component proofs/four-way tuples unavailable, C6 joint witnesses inadmissible, and GLM repeat-pair preselection admissibility remains unresolved.
```

Recorded process exit code: `0`.

## R2 condition register at filing

| Condition | Status |
|---|---|
| C1: M03 and split documentation | Open; two clarifying sentences remain. |
| C2: repeat-pair admissibility | Open; owner decision required under Rev11 C2. |
| C3: parent-design citation | Closed. |
| C4: script execution and safety | Execution PASS; this transcript-based evidence record is filed, but native raw log files were not retained. |
| C5: distinct-denomination precondition | Closed for the 58 packaged fixtures. |

**Overall R2 status:** PASS WITH CONDITIONS for candidate-design review; not adopted. This evidence does not authorize solver construction or execution. The specific C2 design-admissibility question remains for owner disposition.
