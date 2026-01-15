# Error Analysis

Looking at the three faulty specs and documenting why they cant be implemented.

---

## Spec 1: RiskManager

```yaml
module: RiskManager
logic:
  max_position_size:
    formula: "optimal_kelly_fraction"
    constraints:
      - "position <= max_size"
```

### Whats wrong

- `optimal_kelly_fraction` isnt defined anywhere. Theres multiple kelly formulas out there and I dont know which one they want
- No inputs specified - what data am I supposed to use?
- `max_size` shows up in constraints but its also what were trying to calculate? doesnt make sense

### Why I cant implement this

Without knowing the actual formula I literally cant write the code. Kelly criterion needs win probability and payoff ratio at minimum, none of which are provided.

### Questions I'd ask

1. What exact formula should I use for kelly? the standard one? fractional?
2. What inputs feed into this?
3. What is max_size referring to?

---

## Spec 2: PortfolioBuilder

```yaml
module: PortfolioBuilder
logic:
  allocation:
    method: "use best judgment"
    target_positions: 20
```

### Whats wrong

- "use best judgment" is literally not an algorithm. I cant code judgment
- target_positions: 20 - 20 what? stocks? percent? 
- No optimization objective, no constraints, nothing

### Why I cant implement this

You cant turn "best judgment" into deterministic code. Every run would be different. Theres no logic here to translate.

### Questions I'd ask

1. What algorithm - mean variance? equal weight? risk parity?
2. What am I optimizing for?
3. What does 20 mean exactly
4. Any constraints like max position size?

---

## Spec 3: ExecutionEngine

```yaml
module: ExecutionEngine
logic:
  timing:
    rule: "execute when market is favorable"
  slippage:
    adjustment: "minimize as much as possible"
```

### Whats wrong

- "market is favorable" - favorable how? based on what metric?
- "minimize as much as possible" isnt a number I can target

### Why I cant implement this

No measurable conditions = no if statement I can write. Whats the threshold? Whats even being measured? And minimizing "as much as possible" is meaningless without a target or cost function.

### Questions I'd ask

1. How do I measure if market is favorable? spread? volume? volatility?
2. What slippage target in bps?
3. What execution algo - TWAP? VWAP?
4. What happens if favorable conditions never come?

---

## Bottom line

All three specs are missing the actual logic. Theyre basically wishful thinking in yaml format. Need concrete formulas, thresholds, and algorithms before any of these can be turned into code.
