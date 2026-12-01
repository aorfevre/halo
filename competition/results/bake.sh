#!/usr/bin/env bash
# usage: bake.sh <name> <dataset_dir> <mode chat|text> <backend hf|gigatoken> <num_proc> [profile]
set -u
B=${BENCH_ROOT:?set BENCH_ROOT}; name=$1; data=$2; mode=$3; backend=$4; np=$5; prof=${6:-}
cd "${HALO_REPO:?set HALO_REPO}"; export HF_DATASETS_CACHE=$B/hfcache PYTHONPATH=$PWD
args=(--input "$data" --output "$B/out/$name" --overwrite --model_name_or_path Qwen/Qwen3-0.6B --max_length 4096 --num_proc "$np" --tokenizer_backend "$backend")
[ "${PACK:-1}" = 1 ] && args+=(--pack_sequences)
if [ "$mode" = chat ]; then args+=(--mode chat --conversation_field messages --train_on_completions_only --assistant_message_template $'<|im_start|>assistant\n'); else args+=(--mode text --text_field text); fi
py=(${PYTHON:-$B/.venv/bin/python}); [ -n "$prof" ] && py+=(-m cProfile -o "$B/logs/$name.prof")
export HF_DATASETS_CACHE=$B/hfcache-bench; rm -rf "$HF_DATASETS_CACHE"   # cold datasets cache each run, so nothing is reused between runs
t0=$(date +%s.%N)
"${py[@]}" scripts/before_training/prepare_dataset.py "${args[@]}" > "$B/logs/$name.log" 2>&1; rc=$?
t1=$(date +%s.%N)
echo "$name rc=$rc wall=$(awk "BEGIN{print $t1-$t0}")s"
grep -oE '[0-9:]{8},[0-9]+ INFO \[[^]]+\] Main \(rank 0\)(\.\.\.| completed)' "$B/logs/$name.log" | sed -E 's/ INFO / /; s/ Main \(rank 0\)//'
