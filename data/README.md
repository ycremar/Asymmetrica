# Data

Raw/processed data and daily snapshots are local and gitignored. Do not commit
restricted or personal data. A future storage adapter should support immutable
point-in-time observations keyed by series, observation date, release time and
vintage. Record source URL, units, retrieved_at (UTC), status and any transformations.
Never silently forward-fill missing values or overwrite older vintages.
See docs/sources.md for the candidate source registry.
