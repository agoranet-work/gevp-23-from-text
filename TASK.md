# Task: implement GEVP-23 from its text

**Goal.** Find out whether draft-gravit-gevp-23 can be implemented by someone who has only the text. The four existing implementations (Python, Rust, Go, TypeScript) come from one team, so their agreement does not answer that.

**A failed case is a useful result.** The most valuable thing you can send back is a list of places where the text left you guessing.

## What to build

A program, in any language, that takes requests and returns Decision Records:

```
<your program> <requests.json> <registry stem>
```

Implement these sections of `draft/draft-gravit-gevp-23.txt`:

- Sections 3 to 7: states, data types, signatures, independence, Verifier Registry, screening, freshness
- Section 8: Mandate State
- Section 9: Decision Record, with its composition, members and evaluation result
- Appendix B: Evidence Profiles

Not needed: Decision Receipts (Section 10), the hybrid signature profile (Section 11) and the CBOR/COSE encoding (Appendix A).

You may use libraries for JSON, SHA3-256, Ed25519 and canonical JSON.

### Input

- `<requests.json>` is a JSON list. Each request has `name` (the artifact_id), `claimed_state` (a state name or null), `evidence` (the Records), `context` and `use_registry`.
- `<registry stem>` names `tests/golden/<stem>.json` and its signatures in `tests/golden/<stem>.json.sig`. Check them against `tests/golden/trust_root.json`. Use the registry only if `use_registry` is true.
- `tests/golden/bindings.json` holds the rules with their identifiers and texts. It is an input of the protocol, not code.

`requests-0.7.json` lists all 197 requests with their case id and registry, without the expected answers.

### Output

One JSON line per request, `i` counting from 0:

```
{"i": 0, "got": <Decision Record>, "evaluation": {"result": "evaluated", "reasons": []}}
{"i": 1, "panic": "why the input was rejected"}
```

`evaluation` is described in Section 9.2, the Decision Record in Section 9.6.

## What not to open

Until you have sent the phase 1 result:

- the repository github.com/gon-foundation/verifier: code, tests, issues, documentation
- the sandbox and the API at gravitverifier.space
- packages, SDKs or articles that contain or explain this code
- the files `tests/golden/*_vectors.json`, `tests/golden/vectors.json` and `conformance/evaluation-0.7.json` in this kit; they hold the expected answers. `run_suite.py` reads them for you.

If you have seen any of this before, please say so. The work is still useful, but the result has to be described differently.

If you work with an AI assistant, tell it the same rules and name it in your report. It may have seen the repository in its training, which neither of you can rule out.

## Phase 1: from the text alone

```
python3 run_suite.py --cmd "<your program>" --phase 1 --out phase1.json
```

This compares the final state, the status, the excluded Records and the evaluation result. It prints the ids of failed cases, not the expected values.

1. Before the first run, write down every place where you had to guess.
2. Run it once and keep that first report unchanged, whatever it shows.
3. Then correct your code as often as you like, still from the text alone. For each correction, note whether it was your mistake or the text's.
4. Send the first report, the last report and your notes. Please do this before you start phase 2.

Some case names hint at the expected outcome. Please do not build on them.

## Phase 2: the whole record

```
python3 run_suite.py --cmd "<your program>" --phase 2 --out phase2.json
```

Now you may open the vector files. You will need them: Section 9.6 defines some members of `convergence_metrics` only by reference to the published vectors, so a full match from the text alone is not expected. Please note every member for which the text was not enough.

The reference code stays closed in this phase too.

## How to report an unclear place

One entry per place:

```
Section:
Quoted words:
Readings I saw:
What I chose, and why:
Cases it affects, if known:
What would have made it clear:
```

Security problems: please report them privately, not in a public issue.

## What to send

- `phase1.json` from the first run and from the last run, and `phase2.json` if you get there
- your list of unclear places
- a link to your code, or the statement that you keep it private
- language, libraries and any AI assistant used
- what you had seen of the reference code before, and your relation to the Foundation (employment, payment, shared projects)

Send it to: implement@gravit.space

## Payment

This is volunteer work. The Foundation does not pay for it, and nobody is paid for a good or a bad result. You can stop at any point; a partial result and your notes are still useful.

## How the result may be described

- Only if phase 2 prints it: "passes gevp-conformance suite version 0.7, result published at [link]".
- Otherwise give the numbers, for example "outcome equal in 171 of 197 cases, written from the text alone".
- A pass shows agreement on these 197 cases. It is not a security audit and no proof of correctness.
- If the text and an expected answer contradict each other, the text decides and the vector is a defect. Please report it.

Your name is published only if you agree. We publish the result whatever it shows.

## What is in this kit

| File | Content |
|---|---|
| `draft/` | draft-gravit-gevp-23 as text and XML |
| `requests-0.7.json` | the 197 requests without expected answers |
| `run_suite.py` | the comparison; Python 3 standard library only, no verifier code |
| `tests/golden/` | registries, Trust Root, bindings and vector files (the vector files hold answers) |
| `conformance/` | the manifest of the suite and the expected evaluation results (answers) |

The data files are byte-identical to release v0.11.0 (commit `ac0908c`). All keys are public test keys. License: Apache-2.0.
