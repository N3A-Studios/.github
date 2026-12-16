# Spec checker (KIT)
What `ci/spec_coverage.py` tells you about a project's requirements.

- **KIT-001** Each requirement gets one result: covered when a test names it, in game when only a check that needs the
  game does, manual or todo when tagged so, otherwise untested. Other files don't count.
- **KIT-002** A test that names a retired or unknown ID, or a prefix one letter off a real one, is a problem.
- **KIT-003** An ID that doesn't parse, is used twice or is in the wrong file is a problem.
- **KIT-004** A British spelling in a spec is a problem, unless it is in backticks.
- **KIT-005** A prefix can have two parts, and a file can hold several prefixes.
