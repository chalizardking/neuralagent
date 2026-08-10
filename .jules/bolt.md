## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.

## 2024-05-24 - [Avoid N+1 queries when serializing SQLModel relationships with Pydantic]
**Learning:** Returning a list of SQLModel instances from a query where the matching Pydantic response model includes an optional relationship (like `thread_task` on `ThreadMessage`) causes an N+1 query issue. The ORM lazily loads the relationship for each item during serialization.
**Action:** Always use `.options(selectinload(Model.relationship))` on the base query to eager-load relationships when they are accessed during Pydantic schema serialization. Also prefer `.join()` over `.has()` for better performance.
