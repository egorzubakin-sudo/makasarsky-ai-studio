set -eu
cd /workspace/makasarsky-ai-studio
for tool in blender ffmpeg ffprobe curl zstd openssl sha256sum; do
  command -v "$tool" >/dev/null
done
if [ ! -x /workspace/baku-runtime/versions/0.6.1/bin/ba ] || [ ! -x /workspace/bin/ba ]; then
  base=https://github.com/anomalyco/baku/releases/download/v0.6.1
  installer=$(mktemp)
  trap 'rm -f "$installer"' EXIT
  curl -fsSL "$base/install.sh" -o "$installer"
  echo "7c192c89b04358efd33bfaaa131deefee0cec7ca9c8aee64cc4dd294784459f8  $installer" | sha256sum -c -
  BAKU_RELEASE_URL="$base" BAKU_PREFIX=/workspace/baku-runtime BAKU_INSTALL=/workspace/bin sh "$installer"
fi
mkdir -p .agents/skills
cp -Rn /workspace/baku-runtime/current/skills/baku .agents/skills/
test -s .agents/skills/baku/SKILL.md
export PATH=/workspace/bin:$PATH BAKU_RUNTIME_DIR=/tmp/baku
ba --session "check$$" session.ping
ba --session "check$$" session.shutdown
