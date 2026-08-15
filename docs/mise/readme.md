# mise - Development Environment Manager

[mise](https://mise.jdx.dev/) (formerly rtx) manages development tools, environment variables, and tasks for this project.

## Installation

```bash
# macOS
brew install mise

# Or via curl
curl https://mise.run | sh

# Activate in your shell (add to ~/.zshrc or ~/.bashrc)
eval "$(mise activate zsh)"  # or bash/fish
```

## Quick Start

```bash
# Install all project tools
mise install

# Or use just
just setup
```

## Configured Tools

The `mise.toml` file configures these tools:

| Tool | Version | Purpose |
|------|---------|---------|
| python | 3.12 | Runtime |
| node | lts | Required for npm packages |
| just | latest | Task runner |
| uv | latest | Fast Python package manager |
| ruff | latest | Python linter/formatter |
| @devcontainers/cli | latest | Dev container CLI for Zed/VS Code |

## Environment Variables

### Configuration Files

| File | Purpose | Git Status |
|------|---------|------------|
| `mise.toml` | Shared config, tools, defaults | Tracked |
| `mise.local.toml` | Local secrets (WF_API_KEY) | **Gitignored** |

### Setting Up Secrets

Use the 1Password bootstrap. Do not type the secret into a file or command argument.

```bash
mise exec -- just secrets-bootstrap-dry-run
mise exec -- just secrets-bootstrap
```

The bootstrap writes only the ignored `mise.local.toml` file. See the [API key guide](../workflowy/api-keys.md).

## Common Commands

```bash
# Install/update all tools
mise install

# Show current environment
mise env --redacted

# Set a tool version
mise use python@3.12

# Run command with mise environment
mise exec -- python --version

# Trust a directory (required for new projects)
mise trust

# Update all tools
mise upgrade
```

## How It Works

1. When you `cd` into the project directory, mise automatically:
   - Adds tool binaries to your PATH
   - Sets environment variables from `mise.toml` and `mise.local.toml`
   - Loads `.env.*` files if configured

2. Tools are installed to `~/.local/share/mise/installs/`

3. Each project can have different tool versions without conflicts

## Troubleshooting

### "Command not found" after installation

```bash
# Ensure mise is activated
eval "$(mise activate zsh)"

# Reshim to update PATH
mise reshim
```

### Environment variables not loading

```bash
# Trust the directory
mise trust

# Check what's being loaded
mise env
```

### Tool version conflicts

```bash
# See which version is active
mise current python

# See where it's coming from
mise where python
```

## References

- [mise Documentation](https://mise.jdx.dev/)
- [mise Configuration](https://mise.jdx.dev/configuration.html)
- [mise Environments](https://mise.jdx.dev/environments/)
- [mise Backends (npm, etc.)](https://mise.jdx.dev/dev-tools/backends/)
