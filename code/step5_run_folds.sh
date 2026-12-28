#!/bin/bash
# Step 5: run the missing folds one after the other, join them, draw the graph and
# push. The work goes to main only if all checks on GitHub are green.
# Use: bash code/step5_run_folds.sh            only run
#      bash code/step5_run_folds.sh shutdown   run, then shut the Mac down
# To keep the Mac on, create the file notes/keep_on before the end.
cd "$(dirname "$0")/.." || exit 1
RUN="caffeinate -i .venv/bin/python -W ignore"
say() { echo "$(date '+%d %b %H:%M') $*"; }

one_fold() {
    export FOLD=$1
    $RUN code/step2_validation_clips.py > /dev/null &&
        $RUN code/step3_one_block.py 2 > /dev/null &&
        $RUN code/step1_baseline.py --split test --count 0 --device mps > /dev/null &&
        $RUN code/step5_test.py > /dev/null
}

push() {  # try again if the internet is away for a moment
    for try in 1 2 3 4 5 6; do
        git push -q origin "$1" && return 0
        say "push of $1 did not work, try $try"
        sleep 60
    done
    return 1
}

checks_are_green() {
    .venv/bin/python - "$(git rev-parse HEAD)" <<'PY'
import json, sys, time, urllib.request

REPO = (
    "Srimonchaari/Attribution-Guided-Mixed-Precision-Quantization-"
    "for-Dynamic-Facial-Expression-Recognition"
)
address = f"https://api.github.com/repos/{REPO}/commits/{sys.argv[1]}/check-runs"
for _ in range(40):
    time.sleep(30)
    try:
        runs = json.load(urllib.request.urlopen(address, timeout=20))["check_runs"]
    except OSError:
        continue
    if len(runs) >= 6 and all(run["status"] == "completed" for run in runs):
        sys.exit(any(run["conclusion"] != "success" for run in runs))
sys.exit(1)
PY
}

publish() {
    .venv/bin/python code/step6_graphs.py &&
        .venv/bin/ruff check -q code &&
        .venv/bin/pytest -q code > /dev/null || { say "a check failed, nothing pushed"; return; }
    git add README.md thesis/graph_five_folds.svg results/*_fold[2-5].json \
        results/step5_all_folds.json &&
        git commit -qm "Add the test results of all five folds" || { say "no commit"; return; }
    say "graph is drawn and results are committed"
    push all-folds || { say "push failed, the work is saved here"; return; }
    if checks_are_green; then
        push all-folds:main && say "all checks green, pushed to main"
    else
        say "checks not green, the work waits on the branch all-folds"
    fi
}

# If a fold is already running, wait for it.
while pgrep -f "run_fold.sh [2-5]" > /dev/null; do sleep 20; done

for fold in 2 3 4 5; do
    for try in 1 2; do
        [ -f "results/step5_test_fold$fold.json" ] && break
        say "fold $fold starts, try $try"
        one_fold "$fold" || say "fold $fold stopped with an error"
    done
    [ -f "results/step5_test_fold$fold.json" ] && say "fold $fold is saved"
done
unset FOLD
if $RUN code/step5_all_folds.py > /dev/null; then
    say "all folds are joined in results/step5_all_folds.json"
    publish
else
    say "the folds could not be joined"
fi
sync
say "finished"

if [ "$1" = "shutdown" ]; then
    osascript -e 'display notification "Shut down in 2 minutes" with title "Thesis run"'
    sleep 120
    if [ -f notes/keep_on ]; then
        say "notes/keep_on exists, the Mac stays on"
    else
        say "shutting down"
        sync
        osascript -e 'tell application "System Events" to shut down'
        sleep 180
        say "still on, an app may block it. Closing the editor and trying again"
        pkill -TERM -f "/Applications/Antigravity IDE.app/Contents/MacOS/"
        sleep 20
        sync
        osascript -e 'tell application "System Events" to shut down' ||
            say "the Mac refused to shut down"
    fi
fi
