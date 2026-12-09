# Slides outline (Markdown only)

1. **Title.** Choosing a lakehouse platform: a constraint-first decision. Customer name, date.
2. **How to read today's numbers.** Documented capability vs measured. TCO is an example from your inputs, not a quote.
3. **The five paths.** On-prem K8s (Ceph RGW, Iceberg, Spark, Trino), Fabric, Databricks, AWS native, GCP native. One line each.
4. **The decision flow.** Questions, vetoes, weights, scores, TCO, sensitivity, recommendation with risk note.
5. **Your constraints.** Filled live from section 1 of the exercise sheet.
6. **Vetoes.** Which paths are out and why.
7. **Criteria and weights.** Proposal vs agreed, with reasons.
8. **What the docs say: governance.** D3 summary: Yes, Partial and TBD counts per path, and the BI gap.
9. **What the docs say: Iceberg is not equally open.** Write access and FGAC limits on Fabric, Databricks, GCP.
10. **What the docs say: capacity under pressure.** D2: smoothing and throttling vs queue and autoscale.
11. **What the docs say: exit.** D4: policies do not travel, egress programs cover transfer only.
12. **Scorecard.** Documented cells plus your cells, with evidence tags.
13. **TCO ranges.** Low and high per path, top driver, growth to 36 months.
14. **Sensitivity.** Does the leader change when a weight moves by 10?
15. **Recommendation and risk note.** Stable or conditional.
16. **Next steps.** What to measure, who owns it, by when.
