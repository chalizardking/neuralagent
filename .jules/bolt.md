## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## 2024-05-18 - Replacing `.has()` with `JOIN` in SQLModel queries
**Learning:** Using relationship `.has()` filters in SQLModel (and SQLAlchemy) generates correlated `EXISTS` subqueries which can be a significant performance bottleneck and cause N+1 query problems. For simple relational filtering, `JOIN` statements are much faster.
**Action:** When querying models and filtering based on their relationship properties, prefer using `.join(RelatedModel).where(RelatedModel.field == value)` instead of `Model.relationship.has(RelatedModel.field == value)`.
