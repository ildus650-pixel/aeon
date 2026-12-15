import json, os, shutil

path = "/home/runner/work/aeon/aeon/memory/topics/price-alert-state.json"
now = "2026-12-15T08:35:04Z"

# Backup for the .bak rolling requirement
shutil.copy(path, path + ".bak")

with open(path) as f:
    state = json.load(f)

state["last_run_at"] = now

tmp = path + ".tmp.json"
with open(tmp, "w") as f:
    json.dump(state, f, indent=2)
    f.write("\n")

# Validate JSON before replacing
with open(tmp) as f:
    json.load(f)

os.replace(tmp, path)
print("state updated, last_run_at=" + state["last_run_at"])
