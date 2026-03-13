---
name: database-transfer
description: Facilitates the seamless transfer or migration of data between databases.
---

# Database Transfer Skill

Use this skill when a user requests the transfer, migration, or synchronization of data from one database (source) to another (destination). This skill ensures data integrity, proper schema mapping, and secure transit regardless of the underlying database technologies.

## When to use
- Migrating data from an old database system to a new one (e.g., SQLite to PostgreSQL, MySQL to MongoDB).
- Backing up or duplicating a database to a secondary location.
- Synchronizing data between environments (e.g., production to staging).
- Exporting data from one format and importing it into a database.

## How to use

### Phase 1 (Analysis)
- Identify the source and destination databases (type, version, location, credentials).
- Analyze the schemas of both databases to identify mapping requirements, discrepancies, and unsupported data types.
- Determine the scope of the transfer (full migration, partial tables, incremental sync).
- Evaluate potential downtime requirements and connection security (e.g., SSH tunnels, SSL/TLS).

### Phase 2 (Execution)
- Establish secure connections to both source and destination databases.
- If necessary, create or update the schema on the destination database to accommodate the incoming data.
- Extract data from the source database (using batching or streaming for large datasets to avoid memory exhaustion).
- Transform the data if schema mapping or data formatting is required.
- Load the data into the destination database. Address any referential integrity constraints (e.g., disabling foreign key checks temporarily, or ordering inserts correctly).

### Phase 3 (Validation)
- Verify that the total record counts match between source and destination for all transferred tables.
- Perform spot-checks on the data to ensure data types and values were correctly preserved (especially dates, blobs, and text encoding).
- Re-enable any constraints or triggers that were disabled during execution.
- Review logs for any skipped records or errors during the transfer process.

## Contingencies & Edge Cases
- **Connection Failures:** If a database is unreachable, prompt the user to verify network access, credentials, and firewall rules. Recommend using secure tunnels if needed.
- **Data Type Mismatches:** If a source data type does not exist in the destination (e.g., transferring JSON from PostgreSQL to a DB that doesn't support it), fall back to storing it as a standard text/string format and notify the user.
- **Large Datasets / OOM Errors:** If the dataset is too large, enforce chunking/pagination during the extract and load phases rather than loading everything into memory at once.
- **Constraint Violations:** If insertions fail due to duplicate keys or foreign key errors, log the specific rows, rollback the current transaction batch, and ask the user how to handle conflicts (e.g., ignore, overwrite, or abort).

## Specifications
- Maintain transaction safety: Wrap load operations in database transactions where supported, allowing for rollback on failure.
- Never hardcode or log plain-text passwords or connection strings.
- Output a final summary report detailing: Start/End time, Tables processed, Rows transferred, Errors encountered.
