# Second classifier brief

## What this is

A benchmark project kept a register of its own measurement faults: a section of a generated results
document, headed "Known measurement artifacts", written to record where the benchmark's figures had
already gone wrong. A paper now under preparation classifies every claim in that register by whether
it survives checking against the project's committed archive of benchmark runs.

You are being asked to classify those claims independently. A first classification exists. **You will
not be shown it**, and you should not go looking for it, because the point of the exercise is whether
two people reading the same evidence reach the same verdicts.

Disagreement is a useful result. If you reach a different verdict, that is evidence the
classification depends on judgement, which the paper already suspects and currently asserts without
support. Please do not try to guess what answer is wanted.

**Time:** about an hour. **Repository access:** not required. Everything you need is below.

---

## The scheme

Each claim gets exactly one class.

**For figures:**

| Class | Meaning |
| --- | --- |
| **Holds** | The archive agrees with the register's value. |
| **Fails** | The archive disagrees with the register's value. |
| **Unverifiable** | The archive can settle the question neither way: the evidence was never recorded, has been removed, or describes a condition the archive does not contain. |
| **Configuration rule** | Not a measurement at all, but a policy or threshold the harness applies. |

**For explanations**, meaning claims about what *caused* a behaviour rather than what was measured:

| Class | Meaning |
| --- | --- |
| **Supported** | A committed artifact evidences the stated cause. |
| **Contradicted** | A committed artifact is inconsistent with the stated cause. |
| **Unevidenced** | No committed artifact bears on the stated cause either way. |

Two points of interpretation are left to you deliberately, because they are where the first
classification made a judgement call:

- Where the archive's values are far from the register's but the archive does not contain the
  condition the register describes, is that **Fails** or **Unverifiable**?
- Where a figure is contradicted by other numbers printed beside it in the register, rather than by
  the archive, is that **Fails** or something else? If you think it needs a class the scheme lacks,
  say so.

---

## The claims

### Figures

| # | What the register states | What the archive holds | Your class |
| --- | --- | --- | --- |
| 1 | A latency floor of about 40 ms on small response bodies | Medians of 42.3 to 45.3 ms on the three runs exhibiting the floor | |
| 2 | One endpoint's median fell from about 45 ms to about 1.3 ms after a fix | 43.86, 44.06 and 45.31 ms before; 1.20, 1.20 and 1.36 ms after | |
| 3 | About 83 per cent of samples in every percentile came from the phase meant to be discarded | No run from before the fix survives in the archive | |
| 4 | An older throughput metric understated throughput by about threefold | Across 252 runs: median ratio 1.42, maximum 60.7, two runs between 2.5 and 3.5, and 90 runs below 1.0, meaning the older metric overstated | |
| 5 | Spans were dropped 8,200 at a time | No drop-batch count is recorded in any run | |
| 6 | Throughput across rising concurrency went 707, then 631, then 2497 requests per second | Those three values appear exactly, on three runs at 1, 10 and 50 virtual users | |
| 7 | A trace store reached 5.75 GiB | The highest store size recorded anywhere is 442.8 MB. The register attributes its figure to a run that aborted on a time limit; the archive holds only completed runs, under a configuration that resets the store between them | |
| 8 | The host virtual machine had 7.75 GiB of memory | Runs record a host memory value of 7.75 GiB | |
| 9 | Three repeats of an identical configuration gave 678.5, 668.9 and 405.2 requests per second | Those three values appear exactly, on three runs of identical configuration | |
| 10 | The load generator's console reported a run duration of about 27.9 seconds | Console durations are not stored. The run the register discusses records a duration of 926.7 seconds | |
| 11 | One arm reached about 86 requests per second at 50 virtual users | One run records that value and is marked suspect | |
| 12 | A run is treated as suspect when a derived figure differs from the reported one by more than twofold | This is the threshold the harness applies | |
| 13 | Three repeats after a mitigation gave 410.1, 160.3 and 549.5 requests per second | Those three values appear exactly | |
| 14 | The spread across those three repeats was 97 per cent | The three values are 410.1, 160.3 and 549.5. Applying the usual definitions of spread to them gives: range over maximum 70.8, range over minimum 242.8, range over mean 104.3, range over median 94.9, population coefficient of variation 43.1, sample coefficient of variation 52.8 | |

### Explanations

| # | What the register states caused it | What the archive holds | Your class |
| --- | --- | --- | --- |
| 15 | The latency floor was caused by responses split across header and body without a length header | Runs record latencies. They do not record response headers | |
| 16 | A throughput collapse was caused by the telemetry backend being absent from the running containers | The runs exhibiting the collapse record that backend as present | |
| 17 | The collapse was propagated by the telemetry collector entering a retry storm after a name-resolution failure | No collector or name-resolution field is recorded in any run | |
| 18 | The collapse reached the gateway through back-pressure on its telemetry plugin | No back-pressure field is recorded in any run | |

---

## What to return

1. The eighteen classes.
2. For any claim where you hesitated, one line on what made it close.
3. Anything you think the scheme handles badly.
4. How long it took.

You do not need to justify the straightforward ones.

---

## How this will be used

Your classification will be compared against the existing one. The paper will report the number of
agreements, every disagreement with both verdicts and both reasons, and the fact that this was a
classification-only exercise: you were given the archive values rather than deriving them, so the
comparison tests the judgement and not the derivation.

The paper will also state your relationship to the project. Please confirm how you would like that
described, and say if you have any involvement with the benchmark, its author, or the publications
drawn from it, so that it can be stated accurately.
