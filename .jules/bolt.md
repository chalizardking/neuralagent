## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## 2024-05-22 - Optimize SQLModel Relationship Queries
**Learning:** Using `.has()` for filtering relationships in SQLModel/SQLAlchemy generates a correlated EXISTS subquery, which can be significantly slower than an INNER JOIN. Additionally, returning models with nested relationships in Pydantic serialization without eager loading (e.g., `selectinload`) causes severe N+1 lazy-load issues.
**Action:** Default to `.join()` instead of `.has()` for relationship filtering where possible, and use `.options(selectinload(...))` on relationship attributes when serializing to schemas that include nested data to avoid N+1 queries.
