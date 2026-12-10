# Week 03 — QA results

This revision has passed 12 local static configuration checks. Actual Docker runtime and browser verification are pending the first GitHub Actions run.

The suite includes 11 runtime checks and 2 browser tests. It measures10 requests before failure,25 with backend1 stopped,10 after restart,and10 after replacement at a changedIP. It also tests direct host/public/private boundaries and actual connection reuse.

Runtime and browser results will be recorded here only after execution. Earlier observations are preserved in [the pre-revision report](audit/pre-revision/qa-results.md).

See [the security audit](docs/SECURITY_AUDIT.md),[the current code](qa_test.py),and[the recording guide](docs/VIDEO_SCRIPT.md).
