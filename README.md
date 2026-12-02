# bindl

A tool for downloading and repackaging binary releases from GitHub (or arbitrary HTTP URLs).

## Overview

Bindl simplifies the process of maintaining mirrors of binary releases from GitHub projects.
It:

1. Fetches the latest (non-draft, non-prerelease) release of a specified GitHub repository,
   or a fixed set of files from HTTP URLs
2. Downloads selected assets based on configurable patterns
3. Extracts specific files from tarballs (`.tar`, `.tar.gz` or `.tar.xz`)
4. Recompresses them with [zopfli](https://github.com/google/zopfli) for optimal compression
5. Organizes them in a customizable directory structure

This directory structure could then be synchronized to remote storage.

## Requirements

- Python 3.11+
- `zopfli` command-line utility

## Installation

```bash
uv tool install "bindl[cli] @ git+https://github.com/akx/bindl"
```

## Usage

```bash
bindl configs/uv.toml -o out/
```

(The `cli` extra adds [rich](https://github.com/Textualize/rich) for nicer logging; it's optional.)

Options:

- `-o`/`--output-dir` (required): where to write the recompressed files
- `--temp-dir` (default `.temp`): where downloads and extracted files are cached between runs

## Configuration

Bindl uses TOML files to specify what to download and how to organize the output.
Here's an example (in fact, `configs/uv.toml`):

```toml
[source]
github = "astral-sh/uv"
included-release-files = [
    ".*darwin.*tar.gz$",
    ".*(x86_64|aarch64).*linux.*gnu.*tar.gz$",
]
included-tarball-member-names = [
    "^.+/uv(x)?$",
]

[target]
gz-pattern = "{release_name}/{asset_name_cleaned|basename|strip_ext}/{name|basename}.gz"
```

### Configuration Options

#### `[source]` Section

The source is either a GitHub repository or a set of HTTP URLs.

Common options:

- `included-tarball-member-names`: List of regex patterns to match files to extract from tarballs

For GitHub sources:

- `github`: GitHub repository in format `owner/repo`
- `included-release-files`: List of regex patterns to match release assets to download

For HTTP sources:

- `http`: A table mapping asset names (used as the downloaded filename, so it must end in `.tar`, `.tar.gz` or `.tar.xz`) to URLs
- `release_name`: Name to use for `{release_name}` (default `current`)

For example (`configs/vscode-cli.toml`):

```toml
[source]
included-tarball-member-names = [
    "^code$",
]

[source.http]
"cli-alpine-x64.tar.gz" = "https://code.visualstudio.com/sha/download?build=stable&os=cli-alpine-x64"
"cli-alpine-arm64.tar.gz" = "https://code.visualstudio.com/sha/download?build=stable&os=cli-alpine-arm64"

[target]
gz-pattern = "{release_name}/{asset_name_cleaned|basename|strip_ext}/{name|basename}.gz"
```

#### `[target]` Section

- `gz-pattern`: Pattern for final output file paths, supporting the following variables:
  - `{release_name}`: Release version (GitHub tag name without a leading `v`), or the configured `release_name` for HTTP sources
  - `{asset_name}`: Original asset filename
  - `{asset_name_cleaned}`: Asset name with project name and version prefixes removed (same as `asset_name` for HTTP sources)
  - `{name}`: Original file path within the tarball

  Filters (applied with `|`):
  - `basename`: Extract basename of a path
  - `strip_ext`: Remove file extension
  - `strip_tar`: Remove .tar extension

## License

MIT
