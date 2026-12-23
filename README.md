# Open call: implement draft-gravit-gevp-23 from its text

Can the protocol draft [draft-gravit-gevp-23](https://datatracker.ietf.org/doc/draft-gravit-gevp/23/) be implemented by someone who has only the text? The four existing implementations (Python, Rust, Go, TypeScript) come from the author's own team, so their agreement does not answer that.

Anyone may take this on. There is no application and no selection: read [TASK.md](TASK.md), write your implementation, run the suite and send the result. This is volunteer work; nobody is paid for it.

- **Task:** [TASK.md](TASK.md), with what to build, what not to open, the two phases and how to report unclear places.
- **Kit:** this repository, also as one archive in [Releases](../../releases). It holds the text of the draft, the 197 requests of gevp-conformance suite 0.7, the registries, the bindings and a comparison script (`run_suite.py`, Python 3 standard library only). It holds no code of the reference implementation.
- **Results to:** implement@gravit.space
- **Author of the draft:** Gravit Open Network Foundation. The data files are byte-identical to release v0.11.0 of its verifier (commit `ac0908c`).

A failed case is a useful result. The text decides: if the text and an expected answer contradict each other, the answer is the defect. Results are published whatever they show; your name only if you agree.

License: Apache-2.0.
