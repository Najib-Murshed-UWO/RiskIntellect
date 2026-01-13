# Risk Scoring Engine - Mathematical Model

## Overview

The Risk Scoring Engine uses a mathematical model to calculate comprehensive risk scores from structured and unstructured signals.

## Mathematical Formulation

### 1. Severity Score (0-100)

The severity score is calculated as a weighted combination of impact, likelihood, and urgency:

```
S = w_i × I + w_l × L + w_u × U + C_adj
```

Where:
- **S** = Severity Score (0-100)
- **I** = Impact Score (0-100)
- **L** = Likelihood Score (0-100)
- **U** = Urgency Score (0-100)
- **w_i** = Impact weight (default: 0.5)
- **w_l** = Likelihood weight (default: 0.3)
- **w_u** = Urgency weight (default: 0.2)
- **C_adj** = Category adjustment factor

**Constraints:**
- w_i + w_l + w_u = 1.0
- 0 ≤ S ≤ 100

**Category Adjustment:**
```
C_adj = S × (multiplier - 1.0)
```

Where multiplier depends on risk category:
- Cyber: 1.2
- Financial: 1.1
- Compliance: 1.15
- Operational: 1.0
- Reputational: 0.9
- Strategic: 0.85

### 2. Impact Score (0-100)

Impact is calculated as a weighted combination of financial, operational, and reputational components:

```
I = w_f × I_financial + w_o × I_operational + w_r × I_reputational + I_keywords
```

Where:
- **I** = Total Impact Score (0-100)
- **I_financial** = Financial Impact Component (0-100)
- **I_operational** = Operational Impact Component (0-100)
- **I_reputational** = Reputational Impact Component (0-100)
- **w_f** = Financial weight (default: 0.4)
- **w_o** = Operational weight (default: 0.4)
- **w_r** = Reputational weight (default: 0.2)
- **I_keywords** = Keyword-based adjustments

**Constraints:**
- w_f + w_o + w_r = 1.0
- 0 ≤ I ≤ 100

#### 2.1 Financial Impact Component

```
I_financial = f(amount, magnitude)
```

Where:
- For amounts ≥ $1M: I_financial = 40 + (amount / 10M) × 60
- For amounts ≥ $1K: I_financial = 20 + (amount / 50K) × 20
- For amounts < $1K: I_financial = 10 + (amount / 5K) × 10

**Capped at 100.**

#### 2.2 Operational Impact Component

```
I_operational = base + keyword_adjustments + entity_adjustments
```

Where:
- base = 50.0
- keyword_adjustments: Based on operational impact keywords
- entity_adjustments: +15 for each critical system entity

#### 2.3 Reputational Impact Component

```
I_reputational = base + keyword_adjustments + category_adjustments
```

Where:
- base = 50.0
- keyword_adjustments: Based on reputational keywords
- category_adjustments: +20 if category is Reputational

### 3. Likelihood Probability (0.0-1.0)

Likelihood probability is calculated using a sigmoid transformation:

```
P = sigmoid(L_score / 20) × category_multiplier
```

Where:
- **P** = Likelihood Probability (0.0-1.0)
- **L_score** = Likelihood Score (0-100)
- **sigmoid(x)** = 1 / (1 + e^(-x))
- **category_multiplier** = Category-specific adjustment (0.9-1.2)

**Sigmoid Function:**
```
sigmoid(x) = 1 / (1 + e^(-x))
```

This transformation ensures:
- Smooth probability curve
- Bounded between 0 and 1
- Non-linear scaling

### 4. Likelihood Score (0-100)

```
L = base + probability_extraction + keyword_adjustments + historical_adjustments + threat_adjustments
```

Where:
- base = 50.0
- probability_extraction: Extracted from text (percentage or keywords)
- keyword_adjustments: Based on likelihood keywords
- historical_adjustments: Based on historical incident rate
- threat_adjustments: Based on active threat intelligence

**Historical Adjustment:**
```
historical_adjustment = min(20, (incidents / similar_risks) × 20)
```

**Threat Adjustment:**
```
threat_adjustment = min(15, active_threats × 5)
```

### 5. Urgency Score (0-100)

```
U = keyword_score OR temporal_pattern_score
```

Where:
- keyword_score: Based on urgency keywords (immediate, urgent, etc.)
- temporal_pattern_score: Based on temporal patterns (within X hours/days)

**Temporal Patterns:**
- "within X hours": 85.0
- "within X days": 70.0
- "within X weeks": 50.0
- "within X months": 30.0

### 6. Time Horizon

Time horizon is determined using a decision function:

```
T = f(urgency_score, temporal_indicators)
```

**Decision Rules:**
- Immediate (0-7 days): urgency ≥ 80 OR explicit "immediate/now/asap"
- Short-term (1-4 weeks): urgency ≥ 60 OR "within week"
- Medium-term (1-6 months): urgency ≥ 40 OR "within month"
- Long-term (6-12 months): urgency ≥ 20 OR "within year"
- Strategic (>12 months): urgency < 20 OR "long-term/strategic"

### 7. Recommended Action

Recommended action uses a decision tree:

```
A = decision_tree(S, P, U)
```

**Decision Tree:**
```
IF S ≥ 80 AND P ≥ 0.7 AND U ≥ 80:
    → IMMEDIATE ACTION REQUIRED
ELIF S ≥ 70 AND P ≥ 0.6:
    → URGENT - Address Within 48 Hours
ELIF S ≥ 60 OR U ≥ 70:
    → HIGH PRIORITY - Address Within 1 Week
ELIF S ≥ 40:
    → MEDIUM PRIORITY - Address Within 1 Month
ELIF S < 40 AND P < 0.3:
    → MONITOR AND REVIEW
ELSE:
    → LOW PRIORITY - Address When Resources Available
```

### 8. Confidence Score (0.0-1.0)

```
C = base + signal_count_adjustment + historical_adjustment + explicit_value_adjustment
```

Where:
- base = 0.5
- signal_count_adjustment = min(0.3, signal_count × 0.1)
- historical_adjustment = 0.1 if historical data available
- explicit_value_adjustment = 0.1 if explicit financial impact

**Constraints:**
- 0.0 ≤ C ≤ 1.0

### 9. Risk Matrix Position

Risk matrix position maps scores to a 5×5 matrix:

```
impact_level = min(5, max(1, floor(impact_score / 20) + 1))
likelihood_level = min(5, max(1, floor(likelihood_score / 20) + 1))
```

**Matrix:**
```
        Likelihood
        1    2    3    4    5
I  1  [Low][Low][Med][Med][High]
m  2  [Low][Med][Med][High][High]
p  3  [Med][Med][High][High][Crit]
a  4  [Med][High][High][Crit][Crit]
c  5  [High][High][Crit][Crit][Crit]
t
```

## ML Model Placeholder

For ML-based scoring, the model would use:

```
S_ml = ML_model(features)
```

Where features include:
- Text embeddings
- Entity features
- Historical patterns
- Structured data features
- Category encodings

**Training:**
- Input: Risk signals
- Output: Severity, Impact, Likelihood scores
- Model: Gradient Boosting, Random Forest, or Neural Network

## Scenario-Based Reasoning Placeholder

For scenario-based scoring:

```
S_scenario = Σ(w_i × S_i) / Σ(w_i)
```

Where:
- S_i = Score for scenario i
- w_i = Weight for scenario i

**Scenarios:**
- Best case
- Most likely
- Worst case
- Multiple what-if scenarios

## Example Calculation

**Input:**
- Text: "Critical data breach affecting 10,000 customers. Estimated impact: $2.5M. Likelihood: 75%. Immediate action required."
- Category: Cyber
- Entities: [database, customer data]

**Calculation:**

1. **Impact Score:**
   - Financial: $2.5M → I_financial = 40 + (2.5/10) × 60 = 55.0
   - Operational: "critical" + "database" → I_operational = 50 + 30 + 15 = 95.0
   - Reputational: "customer" → I_reputational = 50 + 15 = 65.0
   - I = 0.4 × 55 + 0.4 × 95 + 0.2 × 65 = 73.0

2. **Likelihood Score:**
   - Probability: 75% → L = 75.0

3. **Urgency Score:**
   - "immediate" → U = 90.0

4. **Severity Score:**
   - S = 0.5 × 73 + 0.3 × 75 + 0.2 × 90 = 77.0
   - Category adjustment (Cyber: 1.2): S = 77 × 1.2 = 92.4

5. **Likelihood Probability:**
   - P = sigmoid(75/20) = sigmoid(3.75) ≈ 0.977

6. **Time Horizon:**
   - U = 90 → IMMEDIATE

7. **Recommended Action:**
   - S = 92.4, P = 0.977, U = 90 → IMMEDIATE ACTION REQUIRED

## Validation

The model should satisfy:
1. **Monotonicity**: Higher impact/likelihood → Higher severity
2. **Boundedness**: All scores within [0, 100] or [0, 1]
3. **Consistency**: Similar inputs → Similar outputs
4. **Calibration**: Probability estimates match actual frequencies

## Extensibility

The model can be extended with:
- Additional impact dimensions
- Custom weights per organization
- Industry-specific adjustments
- Temporal decay functions
- Risk aggregation formulas
