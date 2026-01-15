# LLM Engineer Assessment

My submission for the scoring engine assessment.

## What I did

### Part 1 - ScoringEngine

Built the scoring engine based on the yaml spec. Main things:
- Z-score normalization done per sector (not globally)
- Multiply by confidence after normalizing  
- Filter out low confidence (<0.3) and low normalized score (<0.5)
- Clip final scores to -3 to 3

Had to handle the zero stddev case - when all scores in a sector are the same, just return 0 for normalized score instead of dividing by zero.

One thing I wasnt sure about: the spec says to exclude items that dont meet criteria, but doesnt say whether to skip scoring them. I computed scores for everything and just marked excluded=true where applicable.

### Part 2 - Guardrails

Made a validation class that checks for:
- External api imports (requests, urllib, etc)
- Random module usage (bad for determinism)
- Input/output schema validation
- Reproducibility check

I didnt ban all imports since we need math and typing. Just the ones that would make the code non-deterministic or call external services.

### Part 3 - Error Analysis

Went through each broken spec and wrote up why its not implementable. Basically they all have vague language instead of actual formulas.

## Running tests

```bash
cd submission
python part1/test_scoring_engine.py
python part2/test_guardrails.py
```

Or with unittest:
```bash
python -m unittest part1.test_scoring_engine part2.test_guardrails
```

## Files

- part1/scoring_engine.py - main implementation
- part1/test_scoring_engine.py - tests for part 1
- part2/guardrails.py - validation framework
- part2/test_guardrails.py - tests for part 2  
- part3/error_analysis.md - analysis of broken specs
