# Notebook

[`nb_contoso_data_quality.py`](nb_contoso_data_quality.py) is the Git-friendly PySpark version of the Fabric notebook. It assumes `lh_contoso_analytics` is attached as the default Lakehouse and the Bronze tables listed in the pipeline manifest already exist.

The code contains no workspace IDs or credentials. Review the source-column aliases and business thresholds before applying the pattern to another dataset.

