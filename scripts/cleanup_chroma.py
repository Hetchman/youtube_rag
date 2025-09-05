import os, shutil, glob, json

proj = r'C:\Users\hdome\Documents\Projects\Trials\Backup\warp_youtuber'
canonical = os.path.abspath(os.path.join(proj, 'chroma_db'))

candidates = []
# Possible stray locations
home_db = os.path.join(os.path.expanduser('~'), 'chroma_db')
if os.path.isdir(home_db):
    candidates.append(home_db)
pipe_db = os.path.join(proj, 'rag_pipeline', 'chroma_db')
if os.path.isdir(pipe_db):
    candidates.append(pipe_db)
# Backups at project root
for p in glob.glob(os.path.join(proj, 'chroma_db_backup_*')):
    if os.path.isdir(p):
        candidates.append(p)

# Remove duplicates and normalize
seen = set()
unique = []
for p in candidates:
    ap = os.path.abspath(p)
    if ap not in seen:
        seen.add(ap)
        unique.append(ap)

report = {'canonical': canonical, 'to_delete': [], 'deleted': [], 'skipped': []}
for p in unique:
    if os.path.abspath(p) == canonical:
        report['skipped'].append({'path': p, 'reason': 'canonical'})
        continue
    report['to_delete'].append(p)

# Perform deletion
for p in list(report['to_delete']):
    try:
        shutil.rmtree(p)
        report['deleted'].append(p)
    except Exception as e:
        report['skipped'].append({'path': p, 'reason': str(e)})

print(json.dumps(report, indent=2))

