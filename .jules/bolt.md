## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## 2024-05-25 - [Optimize SQLModel Existence checks using INNER JOIN]
**Learning:** Checking for relationship existence across tables using `.has()` creates an inefficient correlated EXISTS subquery, which can result in an N+1 query execution on the database level.
**Action:** Replace `.has()` relationship lookups with `.join(Table)` combined with `.where(and_(...))` to allow the database to resolve the dependency natively using an INNER JOIN.
