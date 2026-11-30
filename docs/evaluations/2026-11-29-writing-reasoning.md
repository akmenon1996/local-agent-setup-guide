# Writing and reasoning trial record — November 29, 2026

Synthetic fixtures, existing Qwen3.5 9B MLX 4-bit, 8192 context, one request at a time, temperature0.2, maximum256 output tokens. First call used --ensure; helper elapsed includes setup when necessary. Later calls reused the loaded model. Outcomes are guide-reviewed, not model self-grades.

| Task | Guide disposition | Helper elapsed seconds | Measured output tokens |
| --- | --- | ---: | ---: |
| rewrite | revised | 13.856 | 47 |
| summary | accepted | 4.694 | 58 |
| extract | accepted | 2.316 | 22 |
| constraints | revised | 3.765 | 41 |
| missing-premise | accepted | 3.175 | 37 |
| tradeoff | revised | 3.704 | 43 |
| constraints-correction | rejected | 5.675 | 72 |

Three of the six initial proposals were accepted unchanged; three needed repair. The single targeted constraint correction was rejected. These are individual trials, not a statistical benchmark or a measurement of cloud savings.

- **rewrite:** Guide found missing original Tuesday date; repaired chronology while preserving provisional Thursday, Wednesday 3 pm owner deadline and budget caveat.
- **summary:** Compared every requested decision/owner/action/uncertainty with supplied source; exactly 3 bullets, under70 words; savings remains unmeasured.
- **extract:** Parsed JSON; exact keys; Noor, null deadline, compare two drafts, publication blocked; no inferred date.
- **constraints:** C was correct, but only eligible option was false: A also eligible. Guide repaired explanation using independent filter and min-latency check.
- **missing-premise:** Checked quantifiers independently: some reviewed accurate does not imply all accepted accurate; under45 words.
- **tradeoff:** Bounded reviewed drafts was correct next step, but unsupported contrast claimed disabling local writing risks oversight. Guide removed that assertion; retained caveat review and measuring repair time.
- **constraints-correction:** Retry chose A; 4s is slower than3s. Stop and use deterministic ranking.

Guide repairs preserved Tuesday-to-provisional-Thursday chronology; replaced the false eligibility explanation with “A and C qualify; C is faster at3s versus4s”; and removed the unsupported claim that disabling local writing loses oversight. No further retry followed the incorrect correction. Numerical selection belongs in deterministic code.
