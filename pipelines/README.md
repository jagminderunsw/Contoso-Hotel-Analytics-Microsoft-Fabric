# Pipeline

`pl_ingest_contoso_bronze.manifest.json` is a sanitised, source-controlled description of the implemented Fabric pipeline. It intentionally excludes Fabric-generated IDs, credentials, connections and local file paths.

The production pipeline contains 11 parallel Copy activities. Each success path joins the `run_contoso_silver_gold` notebook activity, which starts only after every Bronze table is available.

The verified run completed all 12 activities successfully.

