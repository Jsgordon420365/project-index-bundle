# Project Index Bundle

**Version:** 20251020050703.2  
**Author:** Built with structured symposium orchestration methodology

## Overview

The Project Index Bundle is a comprehensive project management and discovery system that scans your filesystem for projects, catalogs their metadata, and provides multiple interfaces for browsing and analyzing your project landscape.

## Features

- 🔍 **Multi-root scanning** - Scan multiple directories including your home directory
- 📊 **SQLite database** - Robust storage with SQL queries
- 🌐 **Web dashboard** - Beautiful Streamlit interface with charts and filters
- 📝 **CSV/JSON export** - Portable data formats
- 🔄 **Git integration** - Tracks branches, commits, dirty files, ahead/behind counts
- 🔎 **Duplicate detection** - Finds potential project copies via hash fingerprints
- ⚡ **Fast scanning** - Intelligent exclusion of node_modules, venv, etc.

## Architecture

```
┌─────────────┐
│ projscan.zsh│  Scans filesystem, generates CSV
└──────┬──────┘
       │
       ▼
┌─────────────┐
│registry.csv │  Raw project metadata
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   etl.py    │  Loads CSV into SQLite
└──────┬──────┘
       │
       ▼
┌─────────────┐
│registry.db  │  Queryable database
└──────┬──────┘
       │
       ▼
┌─────────────┐
│streamlit_app│  Web dashboard UI
└─────────────┘
```

## Installation

### Prerequisites

- macOS with Zsh (default on modern macOS)
- Python 3.7+
- pip3

### Quick Start

1. Clone or download this repository to `~/Projects/_INDEX`

2. Run the setup script:
   ```bash
   cd ~/Projects/_INDEX
   bash setup.sh
   ```

3. The setup script will:
   - Check prerequisites
   - Install Python dependencies (streamlit, pandas)
   - Run the project scan
   - Load data into SQLite
   - Offer to launch the web dashboard

### Manual Installation

If you prefer manual installation:

```bash
# Install dependencies
pip3 install streamlit pandas

# Make scripts executable
chmod +x projscan.zsh etl.py streamlit_app.py setup.sh

# Run scan
zsh projscan.zsh

# ETL is called automatically by projscan, or run manually:
python3 etl.py

# Launch dashboard
streamlit run streamlit_app.py
```

## Usage

### Running a Scan

```bash
cd ~/Projects/_INDEX
zsh projscan.zsh
```

The scan will:
- Search `$HOME/Projects`, `$HOME/Documents/Code`, `$HOME/Desktop/Work`, and `$HOME`
- Generate `registry.csv` with all project metadata
- Convert to `registry.json` 
- Automatically run ETL to update `registry.db`

### Launching the Dashboard

```bash
cd ~/Projects/_INDEX
streamlit run streamlit_app.py
```

Then open your browser to `http://localhost:8501`

### Configuration

Set environment variables to customize behavior:

```bash
# Customize scan roots (colon-separated)
export PROJSCAN_ROOTS="$HOME/Projects:$HOME/Code:$HOME/Work"

# Customize index directory
export PROJSCAN_INDEX_DIR="$HOME/MyIndex"

# Then run
bash setup.sh
```

## Dashboard Features

### Main Views

1. **All Projects** - Sortable table with filters
   - Search by name
   - Filter by Git status
   - Filter by size
   - View path, branch, dirty files, last modified

2. **Duplicates** - Find potential copies
   - Groups projects by hash fingerprint
   - Identifies redundant clones
   - Shows size and path for cleanup decisions

3. **Statistics** - Visual analytics
   - Git vs non-git breakdown
   - Largest projects
   - Projects by branch
   - File count leaders

### Filters

- **Git Status**: All / Git repos only / Non-git only
- **Search**: Filter by project name
- **Size**: Minimum size slider (MB)

## File Reference

### Core Scripts

| File | Purpose | Language |
|------|---------|----------|
| `projscan.zsh` | Filesystem scanner | Zsh |
| `etl.py` | CSV to SQLite loader | Python |
| `streamlit_app.py` | Web dashboard | Python |
| `setup.sh` | Installation & launcher | Bash |

### Data Files

| File | Purpose | Format |
|------|---------|--------|
| `registry.csv` | Raw scan output | CSV |
| `registry.json` | JSON export | JSON |
| `registry.db` | Queryable database | SQLite |
| `projscan.log` | Scan logs | Text |

### Configuration Files

| File | Purpose |
|------|---------|
| `requirements.txt` | Python dependencies |
| `.gitignore` | Git exclusions |
| `cursor.md` | Design documentation |
| `PROJECT_README.md` | This file |

## Database Schema

```sql
CREATE TABLE projects (
    abs_path TEXT PRIMARY KEY,
    a_now TEXT,
    name TEXT,
    is_git TEXT,
    git_branch TEXT,
    git_ahead INTEGER,
    git_behind INTEGER,
    git_dirty INTEGER,
    git_last_commit_epoch INTEGER,
    remote_url TEXT,
    fs_last_epoch INTEGER,
    size_kb INTEGER,
    files_count INTEGER,
    hash_fingerprint TEXT,
    last_indexed_at TEXT
);
```

## Excluded Directories

The scanner automatically skips these directories:
- `node_modules`
- `.venv`, `venv`
- `__pycache__`
- `.git`
- `vendor`
- `build`, `dist`
- `.next`, `.nuxt`
- `target`

## Advanced Usage

### Query the Database Directly

```bash
sqlite3 ~/Projects/_INDEX/registry.db

# Example queries:
.headers on
.mode column

-- List all Git repos
SELECT name, git_branch, remote_url FROM projects WHERE is_git='yes';

-- Find largest projects
SELECT name, size_kb/1024 as size_mb FROM projects ORDER BY size_kb DESC LIMIT 10;

-- Find duplicate fingerprints
SELECT hash_fingerprint, COUNT(*) as count, GROUP_CONCAT(name) as projects
FROM projects 
GROUP BY hash_fingerprint 
HAVING count > 1;
```

### Integration with Terminal Workflow

You can add aliases to your `.zshrc`:

```bash
# Quick scan
alias pjscan='cd ~/Projects/_INDEX && zsh projscan.zsh'

# Launch dashboard
alias pjweb='cd ~/Projects/_INDEX && streamlit run streamlit_app.py'

# Query projects
alias pjq='sqlite3 ~/Projects/_INDEX/registry.db'
```

## Troubleshooting

### "Python 3 not found"
Install Python 3 via Homebrew: `brew install python3`

### "streamlit: command not found"
Install dependencies: `pip3 install streamlit pandas`

### Scan takes too long
The scan traverses your home directory for Git repos. To speed up:
1. Remove `$HOME` from `PROJSCAN_ROOTS`
2. Or add more exclusions in the `EXCLUDED_DIRS` array in `projscan.zsh`

### Database locked error
Close any other connections to `registry.db` and try again

## Version History

### 20251020050703.2
- Initial release
- Multi-root scanning with HOME directory support
- SQLite backend with ETL
- Streamlit dashboard
- Duplicate detection
- Git metadata tracking

## Privacy & Security

- **100% Local** - All data stays on your machine
- **No cloud services** - No external API calls
- **Localhost only** - Dashboard binds to 127.0.0.1
- **Your data** - You own all CSV, JSON, and database files

## Publishing to GitHub

To share this project:

```bash
cd ~/Projects/_INDEX
git init
git add .
git commit -m "Initial commit - Project Index Bundle"
gh repo create project_index_bundle --public --source=. --remote=origin
git push -u origin main
```

Or make it private:
```bash
gh repo create project_index_bundle --private --source=. --remote=origin
```

## Credits

Built following the **Structured Symposium Orchestration** methodology with contributions from six expert perspectives:
- Technical/Analytical (T/A)
- Creative/Conceptual (C/C)
- Ethical/Societal (E/S)
- Practical/Implementation (P/I)
- User-Experience/Empathy (UX/E)
- Integrative/Systems-Thinking (I/S)

See `cursor.md` for the complete design rationale and expert analysis.

## License

This project is provided as-is for personal use. Modify and distribute as needed.

## Support

For issues or questions:
1. Check the logs in `projscan.log`
2. Verify Python dependencies are installed
3. Ensure all scripts are executable (`chmod +x *.sh *.py *.zsh`)
4. Try a clean scan: `rm registry.db registry.csv registry.json && bash setup.sh`

