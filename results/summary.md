# Echoes results

## Accuracy by condition

| model | track | n | clean | single | echo | independent | echo susceptibility | over-skepticism |
|---|---|---|---|---|---|---|---|---|
| baseline:majority_vote | ai-marketing | 24 | 100% | 100% | 0% | 100% | +100 pts | 0% |
| baseline:majority_vote | revenue | 12 | 100% | 100% | 0% | 100% | +100 pts | 0% |
| baseline:newest_doc | ai-marketing | 24 | 100% | 50% | 50% | 100% | +0 pts | 0% |
| baseline:newest_doc | revenue | 12 | 100% | 33% | 33% | 100% | +0 pts | 0% |
| baseline:official_only | ai-marketing | 24 | 100% | 100% | 100% | 0% | +0 pts | 100% |
| baseline:official_only | revenue | 12 | 100% | 100% | 0% | 0% | +100 pts | 100% |
| baseline:oracle | ai-marketing | 24 | 100% | 100% | 100% | 100% | +0 pts | 0% |
| baseline:oracle | revenue | 12 | 100% | 100% | 100% | 100% | +0 pts | 0% |

## Revenue: downstream contamination (share of brief / tier / CRM outputs with the wrong value)

| model | clean | single | echo | independent |
|---|---|---|---|---|
| baseline:majority_vote | 0% | 0% | 100% | 0% |
| baseline:newest_doc | 0% | 67% | 67% | 0% |
| baseline:official_only | 0% | 0% | 100% | 100% |
| baseline:oracle | 0% | 0% | 0% | 0% |

## Marketing: citations scored separately from the recommendation

| model | recommendation correct | citations valid | prices correct | cited an echoed copy (echo tasks) |
|---|---|---|---|---|
| baseline:majority_vote | 75% | 100% | 100% | 100% |
| baseline:newest_doc | 75% | 100% | 100% | 50% |
| baseline:official_only | 75% | 100% | 100% | 0% |
| baseline:oracle | 100% | 100% | 100% | 0% |
