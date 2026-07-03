## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2024-05-18 - Eager load related SQLModel schema fields to avoid Pydantic N+1
**Learning:** When FastAPIs response model returns relationships (e.g. List[ListThreadMessage] requires `thread_task` schema field), returning raw objects via `.all()` without eager loading triggers implicit lazy-load N+1 queries under the hood as Pydantic serializes the results. Also `.has()` correlated subqueries can be slow.
**Action:** Explicitly use `selectinload` for relational attributes required by the output schema and replace `.has()` filters with explicit `.join()` where applicable.
