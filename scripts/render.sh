set -eu
export PATH=/workspace/bin:$PATH BAKU_RUNTIME_DIR=/tmp/baku
session="tower$$"
run(){ ba --session "$session" "$@"; }
run session.open --path "$PWD/scene.blend"
trap 'run session.shutdown' EXIT
run scene.validate
run render.sequence --device CPU --out_dir "$PWD/frames" --frame_start 1 --frame_end 120 --fps 24 --encode_mp4 "$PWD/tower.mp4"
