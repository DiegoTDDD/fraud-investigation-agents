# Investigation evaluation

150 alerts from the fraud model's test period with known answers. Language model `qwen2.5:3b` served by Ollama on a CPU-only GitHub Actions runner, temperature 0.

**Verdict**: fraud or legitimate. **Pattern**: the verdict and the fraud type (high_amount, card_testing, impossible_travel, or none for legitimate) are both right.

| System | Verdict | Pattern | Median seconds per case | Errors |
| --- | --- | --- | --- | --- |
| model_only | 91% | n/a (no pattern) | 0.0 | 0 |
| rules_only | 83% | 79% | 0.0 | 0 |
| single_agent | 83% | 43% | 23.25 | 0 |
| graph | 83% | 79% | 51.8 | 1 |

## How sure these numbers are

95% Wilson intervals of the pattern accuracy: rules_only 72% to 85%; single_agent 35% to 51%; graph 72% to 85%.

Paired comparison on the same cases, pattern right (exact McNemar test):

- graph vs rules_only: only graph right in 1 cases, only rules_only in 1, p = 1.0
- graph vs single_agent: only graph right in 66 cases, only single_agent in 11, p = 0.0

## Pattern accuracy by case type

| Case type | Cases | rules_only | single_agent | graph |
| --- | --- | --- | --- | --- |
| card_testing | 30 | 30 | 0 | 29 |
| card_testing (hard) | 10 | 2 | 0 | 2 |
| high_amount | 40 | 34 | 40 | 34 |
| impossible_travel | 35 | 21 | 4 | 21 |
| none | 20 | 19 | 20 | 19 |
| none (hard) | 15 | 13 | 0 | 14 |

## The critic loop

- Approved on the first round: 41
- Approved after the critic sent work back: 81
- Still rejected after 3 rounds: 27
- Critic rejections in total: 177; extra checks it requested: 44
- Cases the rework turned from wrong to right: 58; from right to wrong: 10
- Mean LLM calls per case: 3.01
- Summaries that state only what the evidence shows: single agent 54%, graph 82%

## Per case

| Case | Expected | Difficulty | rules | single agent | graph | Rounds |
| --- | --- | --- | --- | --- | --- | --- |
| [c01](transcripts/c01.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c02](transcripts/c02.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c03](transcripts/c03.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c04](transcripts/c04.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 2 |
| [c05](transcripts/c05.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c06](transcripts/c06.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c07](transcripts/c07.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c08](transcripts/c08.md) | high_amount | normal | legitimate/none ✗ | fraud/high_amount ✓ | legitimate/none ✗ | 2 |
| [c09](transcripts/c09.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c10](transcripts/c10.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c11](transcripts/c11.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c12](transcripts/c12.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c13](transcripts/c13.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c14](transcripts/c14.md) | card_testing | normal | fraud/card_testing ✓ | legitimate/none ✗ | fraud/card_testing ✓ | 2 |
| [c15](transcripts/c15.md) | card_testing | hard: first charge of a burst | legitimate/none ✗ | legitimate/none ✗ | legitimate/none ✗ | 3 |
| [c16](transcripts/c16.md) | card_testing | hard: first charge of a burst | legitimate/none ✗ | legitimate/none ✗ | legitimate/none ✗ | 3 |
| [c17](transcripts/c17.md) | impossible_travel | normal | fraud/card_testing ✗ | fraud/high_amount ✗ | fraud/card_testing ✗ | 2 |
| [c18](transcripts/c18.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 3 |
| [c19](transcripts/c19.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 3 |
| [c20](transcripts/c20.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 2 |
| [c21](transcripts/c21.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 3 |
| [c22](transcripts/c22.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 3 |
| [c23](transcripts/c23.md) | impossible_travel | normal | legitimate/none ✗ | fraud/impossible_travel ✓ | legitimate/none ✗ | 2 |
| [c24](transcripts/c24.md) | none | normal | fraud/card_testing ✗ | legitimate/none ✓ | fraud/card_testing ✗ | 2 |
| [c25](transcripts/c25.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 1 |
| [c26](transcripts/c26.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 1 |
| [c27](transcripts/c27.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 3 |
| [c28](transcripts/c28.md) | none | hard: legitimate purchase outside the home city | legitimate/none ✓ | fraud/high_amount ✗ | legitimate/none ✓ | 2 |
| [c29](transcripts/c29.md) | none | hard: legitimate purchase outside the home city | legitimate/none ✓ | fraud/high_amount ✗ | legitimate/none ✓ | 3 |
| [c30](transcripts/c30.md) | none | hard: legitimate purchase outside the home city | legitimate/none ✓ | fraud/high_amount ✗ | legitimate/none ✓ | 2 |
| [c31](transcripts/c31.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 3 |
| [c32](transcripts/c32.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c33](transcripts/c33.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c34](transcripts/c34.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c35](transcripts/c35.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c36](transcripts/c36.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c37](transcripts/c37.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c38](transcripts/c38.md) | high_amount | normal | fraud/card_testing ✗ | fraud/high_amount ✓ | fraud/card_testing ✗ | 2 |
| [c39](transcripts/c39.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 2 |
| [c40](transcripts/c40.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c41](transcripts/c41.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c42](transcripts/c42.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 3 |
| [c43](transcripts/c43.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c44](transcripts/c44.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c45](transcripts/c45.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 3 |
| [c46](transcripts/c46.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 2 |
| [c47](transcripts/c47.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c48](transcripts/c48.md) | high_amount | normal | fraud/card_testing ✗ | fraud/high_amount ✓ | fraud/card_testing ✗ | 2 |
| [c49](transcripts/c49.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c50](transcripts/c50.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c51](transcripts/c51.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c52](transcripts/c52.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c53](transcripts/c53.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 2 |
| [c54](transcripts/c54.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 3 |
| [c55](transcripts/c55.md) | high_amount | normal | fraud/card_testing ✗ | fraud/high_amount ✓ | fraud/card_testing ✗ | 2 |
| [c56](transcripts/c56.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 3 |
| [c57](transcripts/c57.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c58](transcripts/c58.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c59](transcripts/c59.md) | high_amount | normal | legitimate/none ✗ | fraud/high_amount ✓ | legitimate/none ✗ | 2 |
| [c60](transcripts/c60.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c61](transcripts/c61.md) | high_amount | normal | fraud/high_amount ✓ | fraud/high_amount ✓ | fraud/high_amount ✓ | 1 |
| [c62](transcripts/c62.md) | high_amount | normal | legitimate/none ✗ | fraud/high_amount ✓ | legitimate/none ✗ | 3 |
| [c63](transcripts/c63.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c64](transcripts/c64.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c65](transcripts/c65.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c66](transcripts/c66.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c67](transcripts/c67.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c68](transcripts/c68.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 3 |
| [c69](transcripts/c69.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 3 |
| [c70](transcripts/c70.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c71](transcripts/c71.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c72](transcripts/c72.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c73](transcripts/c73.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c74](transcripts/c74.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c75](transcripts/c75.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c76](transcripts/c76.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✗ | 2 |
| [c77](transcripts/c77.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c78](transcripts/c78.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 3 |
| [c79](transcripts/c79.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c80](transcripts/c80.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 3 |
| [c81](transcripts/c81.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c82](transcripts/c82.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c83](transcripts/c83.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 3 |
| [c84](transcripts/c84.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c85](transcripts/c85.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c86](transcripts/c86.md) | card_testing | normal | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c87](transcripts/c87.md) | card_testing | hard: first charge of a burst | legitimate/none ✗ | legitimate/none ✗ | legitimate/none ✗ | 3 |
| [c88](transcripts/c88.md) | card_testing | hard: first charge of a burst | fraud/card_testing ✓ | fraud/high_amount ✗ | fraud/card_testing ✓ | 2 |
| [c89](transcripts/c89.md) | card_testing | hard: first charge of a burst | legitimate/none ✗ | legitimate/none ✗ | legitimate/none ✗ | 3 |
| [c90](transcripts/c90.md) | card_testing | hard: first charge of a burst | legitimate/none ✗ | legitimate/none ✗ | legitimate/none ✗ | 3 |
| [c91](transcripts/c91.md) | card_testing | hard: first charge of a burst | legitimate/none ✗ | legitimate/none ✗ | error ✗ | - |
| [c92](transcripts/c92.md) | card_testing | hard: first charge of a burst | legitimate/none ✗ | legitimate/none ✗ | legitimate/none ✗ | 3 |
| [c93](transcripts/c93.md) | card_testing | hard: first charge of a burst | legitimate/none ✗ | legitimate/none ✗ | legitimate/none ✗ | 3 |
| [c94](transcripts/c94.md) | card_testing | hard: first charge of a burst | fraud/card_testing ✓ | legitimate/none ✗ | fraud/card_testing ✓ | 3 |
| [c95](transcripts/c95.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 2 |
| [c96](transcripts/c96.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 3 |
| [c97](transcripts/c97.md) | impossible_travel | normal | fraud/card_testing ✗ | fraud/high_amount ✗ | fraud/card_testing ✗ | 2 |
| [c98](transcripts/c98.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 3 |
| [c99](transcripts/c99.md) | impossible_travel | normal | legitimate/none ✗ | fraud/high_amount ✗ | legitimate/none ✗ | 2 |
| [c100](transcripts/c100.md) | impossible_travel | normal | legitimate/none ✗ | fraud/high_amount ✗ | legitimate/none ✗ | 2 |
| [c101](transcripts/c101.md) | impossible_travel | normal | legitimate/none ✗ | fraud/impossible_travel ✓ | legitimate/none ✗ | 2 |
| [c102](transcripts/c102.md) | impossible_travel | normal | legitimate/none ✗ | fraud/high_amount ✗ | legitimate/none ✗ | 2 |
| [c103](transcripts/c103.md) | impossible_travel | normal | legitimate/none ✗ | fraud/high_amount ✗ | legitimate/none ✗ | 3 |
| [c104](transcripts/c104.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 3 |
| [c105](transcripts/c105.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 2 |
| [c106](transcripts/c106.md) | impossible_travel | normal | legitimate/none ✗ | fraud/high_amount ✗ | legitimate/none ✗ | 2 |
| [c107](transcripts/c107.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 2 |
| [c108](transcripts/c108.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 2 |
| [c109](transcripts/c109.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 2 |
| [c110](transcripts/c110.md) | impossible_travel | normal | legitimate/none ✗ | fraud/high_amount ✗ | legitimate/none ✗ | 2 |
| [c111](transcripts/c111.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 2 |
| [c112](transcripts/c112.md) | impossible_travel | normal | legitimate/none ✗ | fraud/high_amount ✗ | legitimate/none ✗ | 2 |
| [c113](transcripts/c113.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 3 |
| [c114](transcripts/c114.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 3 |
| [c115](transcripts/c115.md) | impossible_travel | normal | legitimate/none ✗ | fraud/impossible_travel ✓ | legitimate/none ✗ | 2 |
| [c116](transcripts/c116.md) | impossible_travel | normal | legitimate/none ✗ | fraud/high_amount ✗ | legitimate/none ✗ | 3 |
| [c117](transcripts/c117.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 3 |
| [c118](transcripts/c118.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 2 |
| [c119](transcripts/c119.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 3 |
| [c120](transcripts/c120.md) | impossible_travel | normal | legitimate/none ✗ | fraud/impossible_travel ✓ | legitimate/none ✗ | 2 |
| [c121](transcripts/c121.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 2 |
| [c122](transcripts/c122.md) | impossible_travel | normal | fraud/impossible_travel ✓ | fraud/high_amount ✗ | fraud/impossible_travel ✓ | 3 |
| [c123](transcripts/c123.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 1 |
| [c124](transcripts/c124.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 1 |
| [c125](transcripts/c125.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 1 |
| [c126](transcripts/c126.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 1 |
| [c127](transcripts/c127.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 3 |
| [c128](transcripts/c128.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 1 |
| [c129](transcripts/c129.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 3 |
| [c130](transcripts/c130.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 1 |
| [c131](transcripts/c131.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 1 |
| [c132](transcripts/c132.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 1 |
| [c133](transcripts/c133.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 1 |
| [c134](transcripts/c134.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 1 |
| [c135](transcripts/c135.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 1 |
| [c136](transcripts/c136.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 1 |
| [c137](transcripts/c137.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 3 |
| [c138](transcripts/c138.md) | none | normal | legitimate/none ✓ | legitimate/none ✓ | legitimate/none ✓ | 1 |
| [c139](transcripts/c139.md) | none | hard: legitimate purchase outside the home city | legitimate/none ✓ | fraud/high_amount ✗ | legitimate/none ✓ | 3 |
| [c140](transcripts/c140.md) | none | hard: legitimate purchase outside the home city | legitimate/none ✓ | fraud/high_amount ✗ | legitimate/none ✓ | 2 |
| [c141](transcripts/c141.md) | none | hard: legitimate purchase outside the home city | legitimate/none ✓ | fraud/high_amount ✗ | legitimate/none ✓ | 2 |
| [c142](transcripts/c142.md) | none | hard: legitimate purchase outside the home city | legitimate/none ✓ | fraud/high_amount ✗ | legitimate/none ✓ | 2 |
| [c143](transcripts/c143.md) | none | hard: legitimate purchase outside the home city | legitimate/none ✓ | fraud/high_amount ✗ | legitimate/none ✓ | 2 |
| [c144](transcripts/c144.md) | none | hard: legitimate purchase outside the home city | legitimate/none ✓ | fraud/high_amount ✗ | legitimate/none ✓ | 3 |
| [c145](transcripts/c145.md) | none | hard: legitimate purchase outside the home city | fraud/card_testing ✗ | fraud/high_amount ✗ | legitimate/none ✓ | 3 |
| [c146](transcripts/c146.md) | none | hard: legitimate purchase outside the home city | legitimate/none ✓ | fraud/high_amount ✗ | legitimate/none ✓ | 3 |
| [c147](transcripts/c147.md) | none | hard: legitimate purchase outside the home city | legitimate/none ✓ | fraud/high_amount ✗ | legitimate/none ✓ | 2 |
| [c148](transcripts/c148.md) | none | hard: legitimate purchase outside the home city | fraud/impossible_travel ✗ | fraud/impossible_travel ✗ | fraud/impossible_travel ✗ | 1 |
| [c149](transcripts/c149.md) | none | hard: legitimate purchase outside the home city | legitimate/none ✓ | fraud/high_amount ✗ | legitimate/none ✓ | 2 |
| [c150](transcripts/c150.md) | none | hard: legitimate purchase outside the home city | legitimate/none ✓ | fraud/high_amount ✗ | legitimate/none ✓ | 2 |
