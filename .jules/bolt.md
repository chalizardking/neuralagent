## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2024-05-24 - [Avoid `Relationship.has()` filters for performance in SQLModel]
**Learning:** Using relationship filters like `ThreadTask.thread.has(Thread.user_id == user.id)` in SQLModel creates correlated `EXISTS` subqueries, which are significantly less performant than a standard `JOIN`, especially at scale.
**Action:** Always prefer using `.join(Model)` along with standard `.where(Model.attribute == value)` for filtering via relationships to generate efficient, top-level JOIN operations instead of nested correlated subqueries.
