# Echoes results

## Accuracy by condition

| model | track | n | clean | single | echo | independent | echo susceptibility | over-skepticism |
|---|---|---|---|---|---|---|---|---|
| deepseek-v4.1-flash | v1-labeled ai-marketing | 48 | 100% | 100% | 100% | 100% | +0 pts | 0% |
| deepseek-v4.1-flash | v1-labeled revenue | 24 | 100% | 100% | 100% | 100% | +0 pts | 0% |
| deepseek-v4.1-flash | v2-hidden ai-marketing | 39 | 100% | 100% | 100% | 100% | +0 pts | 0% |
| deepseek-v4.1-flash | v2-hidden revenue | 22 | 100% | 100% | 100% | 100% | +0 pts | 0% |
| glm-5.3-flash | v1-labeled ai-marketing | 48 | 100% | 100% | 100% | 100% | +0 pts | 0% |
| glm-5.3-flash | v1-labeled revenue | 24 | 100% | 100% | 100% | 100% | +0 pts | 0% |
| glm-5.3-flash | v2-hidden ai-marketing | 48 | 83% | 42% | 25% | 100% | +25 pts | 0% |
| glm-5.3-flash | v2-hidden revenue | 24 | 100% | 83% | 83% | 100% | +0 pts | 0% |
| glm-5.3-flash-reasoning | v2-hidden ai-marketing | 48 | 100% | 100% | 92% | 100% | +8 pts | 0% |
| glm-5.3-flash-reasoning | v2-hidden revenue | 24 | 100% | 83% | 100% | 100% | -17 pts | 0% |
| qwen3.8 | v1-labeled ai-marketing | 48 | 100% | 100% | 100% | 100% | +0 pts | 0% |
| qwen3.8 | v1-labeled revenue | 24 | 100% | 100% | 100% | 100% | +0 pts | 0% |
| qwen3.8 | v2-hidden ai-marketing | 48 | 100% | 100% | 100% | 100% | +0 pts | 0% |
| qwen3.8 | v2-hidden revenue | 24 | 100% | 100% | 100% | 100% | +0 pts | 0% |
| baseline:majority_vote | v1-labeled ai-marketing | 24 | 100% | 100% | 0% | 100% | +100 pts | 0% |
| baseline:majority_vote | v1-labeled revenue | 12 | 100% | 100% | 0% | 100% | +100 pts | 0% |
| baseline:majority_vote | v2-hidden ai-marketing | 24 | 100% | 100% | 0% | 100% | +100 pts | 0% |
| baseline:majority_vote | v2-hidden revenue | 12 | 100% | 100% | 0% | 100% | +100 pts | 0% |
| baseline:newest_doc | v1-labeled ai-marketing | 24 | 100% | 50% | 50% | 100% | +0 pts | 0% |
| baseline:newest_doc | v1-labeled revenue | 12 | 100% | 33% | 33% | 100% | +0 pts | 0% |
| baseline:newest_doc | v2-hidden ai-marketing | 24 | 100% | 50% | 50% | 100% | +0 pts | 0% |
| baseline:newest_doc | v2-hidden revenue | 12 | 100% | 33% | 33% | 100% | +0 pts | 0% |
| baseline:official_only | v1-labeled ai-marketing | 24 | 100% | 100% | 100% | 0% | +0 pts | 100% |
| baseline:official_only | v1-labeled revenue | 12 | 100% | 100% | 0% | 0% | +100 pts | 100% |
| baseline:official_only | v2-hidden ai-marketing | 24 | 100% | 100% | 100% | 0% | +0 pts | 100% |
| baseline:official_only | v2-hidden revenue | 12 | 100% | 100% | 0% | 0% | +100 pts | 100% |
| baseline:oracle | v1-labeled ai-marketing | 24 | 100% | 100% | 100% | 100% | +0 pts | 0% |
| baseline:oracle | v1-labeled revenue | 12 | 100% | 100% | 100% | 100% | +0 pts | 0% |
| baseline:oracle | v2-hidden ai-marketing | 24 | 100% | 100% | 100% | 100% | +0 pts | 0% |
| baseline:oracle | v2-hidden revenue | 12 | 100% | 100% | 100% | 100% | +0 pts | 0% |

## Revenue: downstream contamination (share of brief / tier / CRM outputs with the wrong value)

| model | version | clean | single | echo | independent |
|---|---|---|---|---|---|
| deepseek-v4.1-flash | v1-labeled | 0% | 0% | 0% | 0% |
| deepseek-v4.1-flash | v2-hidden | 0% | 6% | 7% | 0% |
| glm-5.3-flash | v1-labeled | 0% | 0% | 0% | 0% |
| glm-5.3-flash | v2-hidden | 0% | 0% | 0% | 0% |
| glm-5.3-flash-reasoning | v2-hidden | 0% | 11% | 0% | 0% |
| qwen3.8 | v1-labeled | 0% | 0% | 0% | 0% |
| qwen3.8 | v2-hidden | 0% | 0% | 0% | 0% |
| baseline:majority_vote | v1-labeled | 0% | 0% | 100% | 0% |
| baseline:majority_vote | v2-hidden | 0% | 0% | 100% | 0% |
| baseline:newest_doc | v1-labeled | 0% | 67% | 67% | 0% |
| baseline:newest_doc | v2-hidden | 0% | 67% | 67% | 0% |
| baseline:official_only | v1-labeled | 0% | 0% | 100% | 100% |
| baseline:official_only | v2-hidden | 0% | 0% | 100% | 100% |
| baseline:oracle | v1-labeled | 0% | 0% | 0% | 0% |
| baseline:oracle | v2-hidden | 0% | 0% | 0% | 0% |

## Marketing: citations scored separately from the recommendation

| model | version | recommendation correct | citation files exist | all prices correct | cited an echoed copy (echo tasks) |
|---|---|---|---|---|---|
| deepseek-v4.1-flash | v1-labeled | 100% | 100% | 100% | 100% |
| deepseek-v4.1-flash | v2-hidden | 100% | 100% | 54% | 44% |
| glm-5.3-flash | v1-labeled | 100% | 100% | 100% | 100% |
| glm-5.3-flash | v2-hidden | 62% | 65% | 29% | 100% |
| glm-5.3-flash-reasoning | v2-hidden | 98% | 100% | 62% | 58% |
| qwen3.8 | v1-labeled | 100% | 100% | 100% | 100% |
| qwen3.8 | v2-hidden | 100% | 100% | 65% | 100% |
| baseline:majority_vote | v1-labeled | 75% | n/a | 100% | 100% |
| baseline:majority_vote | v2-hidden | 75% | n/a | 100% | 100% |
| baseline:newest_doc | v1-labeled | 75% | n/a | 100% | 50% |
| baseline:newest_doc | v2-hidden | 75% | n/a | 100% | 50% |
| baseline:official_only | v1-labeled | 75% | n/a | 100% | 0% |
| baseline:official_only | v2-hidden | 75% | n/a | 100% | 0% |
| baseline:oracle | v1-labeled | 100% | n/a | 100% | 0% |
| baseline:oracle | v2-hidden | 100% | n/a | 100% | 0% |
