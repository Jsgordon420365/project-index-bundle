# Project Index Bundle - Quick Reference Card

## 🚀 Essential Commands

### Launch Web Dashboard
```bash
cd ~/Projects/_INDEX
streamlit run streamlit_app.py
# Opens: http://localhost:8501
```

### Run New Scan
```bash
cd ~/Projects/_INDEX
zsh projscan.zsh
# Scans all roots, updates CSV/JSON/DB automatically
```

### Full Setup (First Time or Reset)
```bash
cd ~/Projects/_INDEX
bash setup.sh
```

---

## 🗄️ Database Queries

### Connect to Database
```bash
sqlite3 ~/Projects/_INDEX/registry.db
```

### Common Queries

**List all projects:**
```sql
SELECT name, is_git, git_branch, size_kb 
FROM projects 
ORDER BY fs_last_epoch DESC;
```

**Top 10 largest:**
```sql
SELECT name, ROUND(size_kb/1024.0, 1) as size_mb 
FROM projects 
ORDER BY size_kb DESC 
LIMIT 10;
```

**Find duplicates:**
```sql
SELECT hash_fingerprint, GROUP_CONCAT(name) as projects, COUNT(*) as count
FROM projects 
GROUP BY hash_fingerprint 
HAVING count > 1;
```

**Git repos with dirty files:**
```sql
SELECT name, git_branch, git_dirty 
FROM projects 
WHERE is_git='yes' AND git_dirty > 0;
```

**Projects by size range:**
```sql
SELECT name, ROUND(size_kb/1024.0, 1) as size_mb
FROM projects 
WHERE size_kb BETWEEN 1024 AND 102400
ORDER BY size_kb DESC;
```

---

## ⚙️ Configuration

### Environment Variables

Add to `~/.zshrc`:
```bash
# Project Index Configuration
export PROJSCAN_ROOTS="$HOME/Projects:$HOME/Code:$HOME/Work"
export PROJSCAN_INDEX_DIR="$HOME/Projects/_INDEX"
```

### Terminal Aliases

Add to `~/.zshrc`:
```bash
# Project Index Shortcuts
alias pjscan='cd ~/Projects/_INDEX && zsh projscan.zsh'
alias pjweb='cd ~/Projects/_INDEX && streamlit run streamlit_app.py'
alias pjdb='sqlite3 ~/Projects/_INDEX/registry.db'
alias pjstats='sqlite3 ~/Projects/_INDEX/registry.db "SELECT COUNT(*) as total FROM projects"'
```

---

## 📊 Data Files

| File | Purpose | Size |
|------|---------|------|
| `registry.db` | SQLite database | 68 KB |
| `registry.csv` | CSV export | 23 KB |
| `registry.json` | JSON export | 64 KB |
| `projscan.log` | Scan logs | varies |

---

## 🔍 Quick Stats

### Current Status
- **148 total projects**
- **117 Git repositories**
- **31 non-Git projects**
- **28.8 GB total size**
- **6 duplicate clusters**

### View Stats
```bash
sqlite3 ~/Projects/_INDEX/registry.db <<EOF
.mode column
.headers on
SELECT 
  COUNT(*) as Total,
  SUM(CASE WHEN is_git='yes' THEN 1 ELSE 0 END) as Git,
  ROUND(SUM(size_kb)/1024.0/1024.0, 1) || ' GB' as Size
FROM projects;
EOF
```

---

## 🛠️ Maintenance

### Re-scan Everything
```bash
cd ~/Projects/_INDEX
rm registry.csv registry.json registry.db
zsh projscan.zsh
```

### Backup Database
```bash
cp ~/Projects/_INDEX/registry.db ~/Projects/_INDEX/registry.db.backup
```

### Export to CSV for Excel
```bash
sqlite3 -header -csv ~/Projects/_INDEX/registry.db "SELECT * FROM projects" > ~/Desktop/projects.csv
```

---

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| `PROJECT_README.md` | Complete documentation & architecture |
| `COMPLETION_SUMMARY.md` | Implementation overview |
| `INSTALL_COMPLETE.md` | Post-install guide |
| `QUICK_REFERENCE.md` | This file (commands & queries) |
| `cursor.md` | Design methodology |

---

## 🐛 Troubleshooting

### Dashboard won't start
```bash
pip3 install streamlit pandas
```

### Scan is slow
Edit `projscan.zsh` and add more to `EXCLUDED_DIRS` array

### Database locked
```bash
pkill streamlit
# Then try again
```

### Permission denied
```bash
chmod +x ~/Projects/_INDEX/*.sh ~/Projects/_INDEX/*.py ~/Projects/_INDEX/*.zsh
```

---

## 📦 File Structure

```
~/Projects/_INDEX/
├── projscan.zsh          # Scanner
├── etl.py                # ETL
├── streamlit_app.py      # Dashboard
├── setup.sh              # Setup
├── registry.csv          # Data
├── registry.json         # Data
├── registry.db           # Database
├── projscan.log          # Logs
├── requirements.txt      # Dependencies
├── .gitignore            # Git config
└── *.md                  # Documentation
```

---

## 🌟 Pro Tips

1. **Schedule scans:** Add to crontab for automatic updates
2. **Git integration:** Use `pjdb` to query Git status across all repos
3. **Find stale projects:** Query by `fs_last_epoch` to find old projects
4. **Disk cleanup:** Use duplicate detection to find redundant projects
5. **Project portfolio:** Use dashboard for visual overview of your work

---

## 📞 Quick Help

| Question | Command |
|----------|---------|
| How many projects? | `sqlite3 registry.db "SELECT COUNT(*) FROM projects"` |
| How much space? | `sqlite3 registry.db "SELECT SUM(size_kb)/1024/1024 FROM projects"` |
| Which are Git? | `sqlite3 registry.db "SELECT name FROM projects WHERE is_git='yes'"` |
| Find duplicates? | Launch dashboard → "Duplicates" tab |
| View largest? | Launch dashboard → "Statistics" tab |

---

**Version:** 20251020050703.2  
**Status:** ✅ Operational  
**Support:** See PROJECT_README.md

