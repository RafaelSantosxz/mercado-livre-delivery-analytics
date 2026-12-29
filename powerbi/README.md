# Power BI model

The three-page desktop report was built, saved and visually validated on Windows, including month, state and reason slicers. The model contains six active one-to-many relationships across fact and dimension tables; the separate Procon-SP history is disconnected from monthly complaint measures.

The PBIX is intentionally not distributed here: a clean-machine refresh and removal of local source paths have not been verified. Reproduce the aggregate outputs with the pipeline, then use the provided M and DAX scripts as model-building references. The validated Windows report used integer measures, a consistent year-month key and a separate historical page. Check the target Power BI version and locale before importing.

Expected totals with no filters: 3,731 delivery complaints, 441 unresolved, 1,598 assessed, 27.60% unresolved among assessed, 42.83% assessment coverage. August: 1,919 / 236 unresolved; September: 1,812 / 205 unresolved.
