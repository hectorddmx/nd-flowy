# WorkFlowy API key

The WorkFlowy API key gives full access to the WorkFlowy account. Keep this key in 1Password.

## 1Password item

The tracked template uses this secret reference:

```text
op://prj_nakamadevs_nd_flowy/development/WF_API_KEY
```

Create the `development` item in the `prj_nakamadevs_nd_flowy` vault. Add `WF_API_KEY` as a concealed field.

The bootstrap does not create or change the 1Password item.

## Bootstrap

First, sign in to the 1Password CLI. Do not put the API key in a command argument.

To validate the setup without 1Password access, run:

```bash
mise exec -- just secrets-bootstrap-dry-run
```

To create the local secret file, run:

```bash
mise exec -- just secrets-bootstrap
```

The command resolves the tracked reference with `op inject`. It writes the value only to the ignored `mise.local.toml` file.

Mise marks `WF_API_KEY` for redaction in command output.

The command refuses a symbolic link or an invalid existing file. A repeated successful run does not read 1Password again.

Each new clone or worktree needs its own bootstrap run. Never copy `mise.local.toml` into a tracked file.

## Use

Run project commands through `mise exec --`. Mise loads `WF_API_KEY` from `mise.local.toml`.

```bash
mise exec -- just run
```

The application sends the key in the HTTP `Authorization` header. The application does not need a dotenv file.

## Rotation

Rotate the key if a scan finds a real value in Git history. Rotation invalidates the old key immediately.

Get or rotate the key at [beta.workflowy.com/api-key](https://beta.workflowy.com/api-key/).

## Support

For API problems, contact [support@workflowy.com](mailto:support@workflowy.com).

## See also

- [WorkFlowy API reference](./readme.md)
- [About WorkFlowy](./about.md)
