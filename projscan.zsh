#!/usr/bin/env zsh
# ver 20251020050703.2
# Project Scanner - Generates index of all projects
#
# VERSION HISTORY:
# 20251020050703.2 - Added HOME directory scanning, improved JSON handling, 
#                    removed manual JSON concatenation, using Python for CSV->JSON conversion
# 20251020050703.1 - Initial version with multi-root scanning, CSV/JSON output

# ==================== Configuration ====================
# Set default roots if not already set
: ${PROJSCAN_ROOTS:="$HOME/Projects:$HOME/Documents/Code:$HOME/Desktop/Work:$HOME"}
: ${PROJSCAN_INDEX_DIR:="$HOME/Projects/_INDEX"}

# Excluded directories (skip these during scan)
EXCLUDED_DIRS=(
    "node_modules"
    ".venv"
    "venv"
    "__pycache__"
    ".git"
    "vendor"
    "build"
    "dist"
    ".next"
    ".nuxt"
    "target"
)

# ==================== Setup ====================
mkdir -p "$PROJSCAN_INDEX_DIR"
CSV_FILE="$PROJSCAN_INDEX_DIR/registry.csv"
JSON_FILE="$PROJSCAN_INDEX_DIR/registry.json"
LOG_FILE="$PROJSCAN_INDEX_DIR/projscan.log"

# Get current timestamp
A_NOW=$(date +"%Y%m%d%H%M%S")

# ==================== Functions ====================

log_msg() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

is_excluded() {
    local dir="$1"
    local basename=$(basename "$dir")
    for exc in "${EXCLUDED_DIRS[@]}"; do
        if [[ "$basename" == "$exc" ]]; then
            return 0
        fi
    done
    return 1
}

get_project_hash() {
    local project_dir="$1"
    # Create a fingerprint based on file structure and sizes
    # Uses find + md5 for a quick hash
    local hash=$(find "$project_dir" -maxdepth 3 -type f -name "*.json" -o -name "*.md" -o -name "package*.json" -o -name "*.py" 2>/dev/null | \
        head -20 | \
        xargs -I {} sh -c 'stat -f "%z" "{}" 2>/dev/null || echo 0' | \
        md5 | awk '{print $1}')
    echo "${hash:-d41d8cd98f00b204e9800998ecf8427e}"
}

scan_project() {
    local proj_path="$1"
    local proj_name=$(basename "$proj_path")
    
    # Skip if excluded
    if is_excluded "$proj_path"; then
        return
    fi
    
    # Basic info
    local is_git="no"
    local git_branch="NA"
    local git_ahead=0
    local git_behind=0
    local git_dirty=0
    local git_last_commit_epoch=0
    local remote_url="NA"
    
    # Git information
    if [[ -d "$proj_path/.git" ]]; then
        is_git="yes"
        cd "$proj_path"
        
        git_branch=$(git branch --show-current 2>/dev/null || echo "HEAD")
        
        # Get remote URL
        remote_url=$(git remote get-url origin 2>/dev/null || echo "NA")
        
        # Get ahead/behind counts
        local tracking=$(git rev-parse --abbrev-ref --symbolic-full-name @{u} 2>/dev/null)
        if [[ -n "$tracking" ]]; then
            git_ahead=$(git rev-list --count HEAD...$tracking 2>/dev/null || echo 0)
            git_behind=$(git rev-list --count $tracking...HEAD 2>/dev/null || echo 0)
        fi
        
        # Check for dirty files
        git_dirty=$(git status --porcelain 2>/dev/null | wc -l | tr -d ' ')
        
        # Last commit epoch
        git_last_commit_epoch=$(git log -1 --format=%ct 2>/dev/null || echo 0)
        
        cd - > /dev/null
    fi
    
    # Filesystem info
    local fs_last_epoch=$(stat -f "%m" "$proj_path" 2>/dev/null || echo 0)
    local size_kb=$(du -sk "$proj_path" 2>/dev/null | awk '{print $1}' || echo 0)
    local files_count=$(find "$proj_path" -maxdepth 5 -type f 2>/dev/null | wc -l | tr -d ' ')
    local hash_fingerprint=$(get_project_hash "$proj_path")
    
    # Clean values - remove newlines and special characters
    proj_name=$(echo "$proj_name" | tr -d '\n\r' | sed 's/,/_/g')
    git_branch=$(echo "$git_branch" | tr -d '\n\r' | head -1)
    remote_url=$(echo "$remote_url" | tr -d '\n\r')
    
    # Write CSV row
    echo "$A_NOW,$proj_path,$proj_name,$is_git,$git_branch,$git_ahead,$git_behind,$git_dirty,$git_last_commit_epoch,$remote_url,$fs_last_epoch,$size_kb,$files_count,$hash_fingerprint"
}

# ==================== Main Scan ====================

log_msg "Starting project scan..."

# Write CSV header
echo "a_now,abs_path,name,is_git,git_branch,git_ahead,git_behind,git_dirty,git_last_commit_epoch,remote_url,fs_last_epoch,size_kb,files_count,hash_fingerprint" > "$CSV_FILE"

# Split roots by colon and scan each
IFS=':' read -rA roots <<< "$PROJSCAN_ROOTS"

for root in "${roots[@]}"; do
    # Expand ~ to home directory
    root="${root/#\~/$HOME}"
    
    if [[ ! -d "$root" ]]; then
        log_msg "Skip missing root: $root"
        continue
    fi
    
    log_msg "Scanning root: $root"
    
    # Special handling for HOME directory - only scan top-level project folders
    if [[ "$root" == "$HOME" ]]; then
        # Only scan directories that look like projects (have .git, package.json, etc.)
        for dir in "$root"/*; do
            if [[ -d "$dir" && ! -L "$dir" ]]; then
                if [[ -d "$dir/.git" ]] || [[ -f "$dir/package.json" ]] || [[ -f "$dir/requirements.txt" ]] || [[ -f "$dir/Cargo.toml" ]] || [[ -f "$dir/go.mod" ]]; then
                    scan_project "$dir" >> "$CSV_FILE"
                fi
            fi
        done
    else
        # For other roots, scan all directories one level deep
        for dir in "$root"/*; do
            if [[ -d "$dir" && ! -L "$dir" ]]; then
                scan_project "$dir" >> "$CSV_FILE"
            fi
        done
    fi
done

# ==================== Convert CSV to JSON ====================

log_msg "Converting CSV to JSON..."

python3 - "$CSV_FILE" "$JSON_FILE" <<'PYTHON_SCRIPT'
import csv
import json
import sys

csv_file = sys.argv[1]
json_file = sys.argv[2]

data = []
try:
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Convert numeric fields
            for field in ['git_ahead', 'git_behind', 'git_dirty', 'git_last_commit_epoch', 'fs_last_epoch', 'size_kb', 'files_count']:
                try:
                    row[field] = int(row[field])
                except (ValueError, KeyError):
                    row[field] = 0
            data.append(row)
    
    # Write valid JSON
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Converted {len(data)} records to JSON")
    sys.exit(0)
    
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
PYTHON_SCRIPT

if [[ $? -eq 0 ]]; then
    log_msg "✅ JSON validated successfully"
    log_msg "Wrote JSON: $JSON_FILE"
    log_msg "Wrote CSV : $CSV_FILE"
else
    log_msg "❌ JSON conversion failed"
fi

# ==================== Call ETL ====================

if [[ -f "$PROJSCAN_INDEX_DIR/etl.py" ]]; then
    log_msg "Running ETL to update database..."
    python3 "$PROJSCAN_INDEX_DIR/etl.py"
else
    log_msg "⚠️  ETL script not found, skipping database update"
fi

log_msg "Done."

