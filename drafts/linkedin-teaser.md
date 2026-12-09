# LinkedIn teaser draft (not posted)

Rules checked: no em dash, no code, at most 3 hashtags, no closing question. The article link is the own-site URL (to be set at publish time). The repo link goes in the first comment.

---

Open Iceberg and row-level security sit on the same slide in almost every lakehouse pitch. On Databricks, Google Cloud and Fabric, the docs say you often get one or the other per table.

I read the current documentation for all three side by side while building a platform decision kit. What it says today:

Databricks: managed Iceberg tables are writable from external engines, but a table with row filters or column masks is closed to the Iceberg REST catalog. External engines get a read path through cross-engine ABAC, nothing more.

Google Cloud: Iceberg tables in the Lakehouse runtime catalog are open to read and write from open source engines, and they have no fine-grained access control. Governed BigQuery tables enforce masks through the Storage Read API, but row policies with subqueries do not work there.

Fabric: OneLake security filters rows and columns for Fabric engines and for authorized third-party engines, which is still preview. Any other engine cannot read the secured table. Workspace Admins, Members and Contributors are not restricted by these roles at all.

Four of my own earlier claims turned out wrong or outdated once I re-read the pages. The article lists them.

What I would do on a customer platform:
1. Classify tables as open, governed internal or governed shared before choosing a platform.
2. Plan a split for governed shared data: governed source, open filtered derivatives.
3. Put policy migration into the exit plan. Iceberg moves the files, not the policies.
4. Test every access path, because Spark, SQL and BI enforce differently.

Documentation only, read on 9 December 2026. No benchmark, no prices.

Full article: https://firatcelik.tech/writing/<slug-to-be-set>

#DataEngineering #ApacheIceberg #DataGovernance
