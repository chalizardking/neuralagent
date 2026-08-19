## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2024-05-15 - [Batch Update Scope and Performance]
**Learning:** When performing batch `.values()` updates, ensure they are properly scoped using `.in_()` subqueries linked to the parent entity's identifier, to avoid accidentally updating global un-scoped records, and perform bottom-up updates to maintain the referential states through execution.
**Action:** Always scope batch updates starting from the top-level entity (e.g., user_id) down to the leaf entities, using subqueries.
