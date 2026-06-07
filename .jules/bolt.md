## 2024-05-24 - [Avoid `len(query.all()) > 0` for SQLModel existence checks]
**Learning:** Checking for existence using `len(query.all()) > 0` in SQLModel/SQLAlchemy will fully execute the query and load all matching models into memory, leading to an N+1 memory footprint. Also learned from codebase context that calling `.first()` on the result object without `.limit(1)` in this setup fails to prevent full database queries.
**Action:** Always append `.limit(1)` to the `select()` statement before execution (e.g., `db.exec(select(...).limit(1)).first() is not None`) to ensure the DB limits the scan natively.
## 2024-05-24 - [Optimize query data transfer with column selection]
**Learning:** Fetching full SQLAlchemy/SQLModel objects (`select(Model)`) when only specific fields are needed causes unnecessary data serialization and inflates application memory overhead.
**Action:** Always optimize database reads by fetching only the explicitly required fields (e.g., `select(Model.col1, Model.col2)`) when the full model instance is not required, and unpack the returned tuples directly.
