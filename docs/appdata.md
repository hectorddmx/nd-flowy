# Persistent application data

The application stores local persistent data in `.appdata/workflowy_flow.db`. This SQLite database contains synchronized WorkFlowy nodes.

Docker Compose stores the same database in the `workflowy-data` volume. The iCloud bootstrap does not change that volume.

The following paths are not persistent application data:

- `node_modules/`
- `.venv/`
- package caches
- `build/` and `dist/`
- test, lint, and Python caches

## iCloud target

The local `.appdata` link uses this target:

```text
~/Library/Mobile Documents/com~apple~CloudDocs/Documents/appdata/nd-flowy
```

Each clone and worktree can link to the same target. Git ignores the local `.appdata` link.

SQLite and cloud synchronization can conflict during concurrent writes. Run only one application instance against this database.

## Dry-run

Always inspect the plan first:

```bash
mise exec -- just appdata-bootstrap-dry-run
```

The dry-run validates the iCloud root, the target, the local link, and the legacy database path. It changes nothing.

## Link creation

To create and validate the link, run:

```bash
mise exec -- just appdata-bootstrap
```

The command creates the target directory when necessary. It then creates the `.appdata` symbolic link.

The command refuses all conflicting files and links. A repeated successful run only validates the existing link.

## Existing database

The command refuses the operation if `workflowy_flow.db` exists in the repository root. It does not move or delete that database.

Review and back up an existing database before a manual migration. Do not run the application during that migration.
