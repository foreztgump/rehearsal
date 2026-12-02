#!/usr/bin/env bash
#
# test_pull_and_pin.sh — sandbox checks for ollama/pull-and-pin.sh (F20 supply chain).
#
# pull-and-pin needs a live ollama container + real model pulls, so we run it under an
# ISOLATED PATH with STUBS for `docker` (fakes `compose exec ollama ollama …` +
# `compose cp`), `curl` (fakes /api/tags with controllable digests), and a stub
# verify-build.sh — same isolation discipline as test_install.sh. No real Docker,
# no real GPU, no network.
#
#   ./scripts/test_pull_and_pin.sh
#
# Covers the F20 additions:
#   1. each resolved tier records its manifest digest (<KEY>_DIGEST=sha256:…) from
#      /api/tags into ENV_FILE — the mutable :latest tag alone is no longer the pin.
#   2. verify-build.sh gates the FAST/BETTER community rungs; a FAIL falls through the
#      existing ladder to the stock rung (gemma4:e2b / gemma4:e4b).
#   3. a Floor/Better rung that is rebuilt from a Modelfile (TEE-1588: Qwen3.5 Heretic,
#      Gemma Heretic, Huihui Qwen3-4B-2507) is gated as its BUILT model, never as the raw GGUF,
#      and the built name is what gets pinned.
#   4. a community GGUF whose weights blob is not the pinned sha256 is rejected.
set -euo pipefail
cd "$(dirname "$0")/.."
REPO="$PWD"
PASS=0; FAIL=0
ok()  { PASS=$((PASS+1)); printf 'PASS: %s\n' "$1"; }
bad() { FAIL=$((FAIL+1)); printf 'FAIL: %s\n' "$1"; }

bash -n ollama/pull-and-pin.sh && ok "pull-and-pin.sh parses" || bad "pull-and-pin.sh syntax"

readonly -a NEEDED_TOOLS=(dirname grep sed awk head cat env bash mkdir chmod tr sort printf)
build_path() {
  local dir="$1" tool path
  mkdir -p "$dir"
  for tool in "${NEEDED_TOOLS[@]}"; do
    path="$(command -v "$tool")" && ln -sf "$path" "$dir/$tool"
  done
  # python3 is used by pull-and-pin (digest extraction) and by the curl stub.
  path="$(command -v python3)" && ln -sf "$path" "$dir/python3"
}
make_shim() { printf '#!/usr/bin/env bash\n%s\n' "$3" > "$1/$2"; chmod +x "$1/$2"; }

WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT

# A docker stub that fakes `docker compose exec -T ollama ollama <cmd>` + `compose cp`.
# PULL_FAIL_TAGS (space list) → those tags fail `pull`. Present tags come from
# LIST_TAGS. `create` appends the built model to a marker file; FAIL_CREATE=1 makes it fail.
# `rm` appends the removed model to a marker file (RM_LOG, default /dev/null).
docker_stub_body() {
  cat <<'STUB'
# args look like: compose exec -T ollama ollama <cmd> ... | compose cp SRC DST | compose up ...
argv=("$@")
# find the ollama subcommand (token after the service name "ollama")
sub=""; i=0
for a in "$@"; do
  if [ "$a" = "ollama" ] && [ -z "$sub" ] && [ "$i" -gt 0 ]; then
    # the token AFTER this "ollama" (the container/service) is the CLI verb…
    :
  fi
  i=$((i+1))
done
# Simpler: the CLI verb is the 5th arg for `compose exec -T ollama ollama <verb>`.
if [ "${1:-}" = "compose" ] && [ "${2:-}" = "exec" ]; then
  verb="${6:-}"; tag="${7:-}"
  case "$verb" in
    pull)
      for f in $PULL_FAIL_TAGS; do [ "$tag" = "$f" ] && { echo "pull failed: $tag" >&2; exit 1; }; done
      echo "pulled $tag" >&2; exit 0 ;;
    list)
      printf 'NAME\tID\tSIZE\tMODIFIED\n'
      for t in $LIST_TAGS; do printf '%s\tabc123\t1GB\tnow\n' "$t"; done
      exit 0 ;;
    create)
      [ -z "${FAIL_CREATE:-}" ] || { echo "create failed: $tag" >&2; exit 1; }
      echo "$tag" >> "$CREATE_LOG"; exit 0 ;;
    rm)
      echo "$tag" >> "${RM_LOG:-/dev/null}"; exit 0 ;;
    show)
      printf 'FROM /root/.ollama/models/blobs/sha256-%s\n' "${SHOW_BLOB_SHA:-0}"; exit 0 ;;
    *) exit 0 ;;
  esac
fi
if [ "${1:-}" = "compose" ] && [ "${2:-}" = "cp" ]; then echo "${3:-}" >> "${CP_LOG:-/dev/null}"; exit 0; fi
exit 0
STUB
}

# curl stub → fakes GET /api/tags returning a models[] array with a digest per LIST_TAGS.
curl_stub_body() {
  cat <<'STUB'
url=""
for a in "$@"; do case "$a" in http*/api/tags) url="$a";; esac; done
if [ -n "$url" ]; then
  python3 - "$LIST_TAGS" <<'PY'
import json, sys
tags = sys.argv[1].split()
models = [{"name": t, "model": t, "digest": "deadbeef%02d" % (i % 100) + "cafe"} for i, t in enumerate(tags)]
print(json.dumps({"models": models}))
PY
  exit 0
fi
exit 0
STUB
}

run_pin() {  # <bindir> <env_file> extra KEY=VAL env…
  local bindir="$1" envfile="$2"; shift 2
  ( cd "$REPO" && env -i PATH="$bindir" ENV_FILE="$envfile" \
      OLLAMA_BASE_URL="http://127.0.0.1:11434" \
      VERIFY_BUILD_SCRIPT="$WORK/verify-stub.sh" \
      "$@" bash ollama/pull-and-pin.sh >"$WORK/pin.out" 2>&1 )
}

# ---- Scenario 1: FAST happy path records a digest --------------------------
BIN1="$WORK/bin1"; build_path "$BIN1"
make_shim "$BIN1" docker "$(docker_stub_body)"
make_shim "$BIN1" curl "$(curl_stub_body)"
printf '#!/usr/bin/env bash\nexit 0\n' > "$WORK/verify-stub.sh"; chmod +x "$WORK/verify-stub.sh"
ENV1="$WORK/env1"; : > "$ENV1"
if run_pin "$BIN1" "$ENV1" \
      INSTALL_MODELS="fast" \
      PULL_FAIL_TAGS="" \
      LIST_TAGS="evalengine/unbound-e2b:latest" \
      CREATE_LOG="$WORK/create1.log" \
   && grep -q '^OLLAMA_MODEL_FAST=evalengine/unbound-e2b:latest$' "$ENV1" \
   && grep -q '^OLLAMA_MODEL_FAST_DIGEST=sha256:' "$ENV1"; then
  ok "Scenario 1: FAST resolved tag + manifest digest recorded to .env"
else
  bad "Scenario 1: digest not recorded"
  printf -- '--- env1 ---\n%s\n--- out ---\n%s\n' "$(cat "$ENV1")" "$(cat "$WORK/pin.out")"
fi

# ---- Scenario 2: verify FAIL on community rung falls to the stock rung ------
BIN2="$WORK/bin2"; build_path "$BIN2"
make_shim "$BIN2" docker "$(docker_stub_body)"
make_shim "$BIN2" curl "$(curl_stub_body)"
# verify stub FAILS for the community rung1, PASSES for the stock rung.
cat > "$WORK/verify-stub.sh" <<'VS'
#!/usr/bin/env bash
case "$1" in
  evalengine/*|defyma85/*) echo "FAIL: $1" >&2; exit 1 ;;
  *) echo "PASS: $1"; exit 0 ;;
esac
VS
chmod +x "$WORK/verify-stub.sh"
ENV2="$WORK/env2"; : > "$ENV2"
if run_pin "$BIN2" "$ENV2" \
      INSTALL_MODELS="fast" \
      PULL_FAIL_TAGS="" \
      LIST_TAGS="evalengine/unbound-e2b:latest gemma4:e2b" \
      CREATE_LOG="$WORK/create2.log" \
   && grep -q '^OLLAMA_MODEL_FAST=gemma4:e2b$' "$ENV2"; then
  ok "Scenario 2: verify-build FAIL on the community rung falls back to the stock rung"
else
  bad "Scenario 2: no stock fallback on verify FAIL"
  printf -- '--- env2 ---\n%s\n--- out ---\n%s\n' "$(cat "$ENV2")" "$(cat "$WORK/pin.out")"
fi

# ---- Scenario 3: FLOOR rung 1 is rebuilt from its Modelfile; the BUILT model is gated and pinned --
BIN3="$WORK/bin3"; build_path "$BIN3"
make_shim "$BIN3" docker "$(docker_stub_body)"
make_shim "$BIN3" curl "$(curl_stub_body)"
# verify stub would FAIL the raw GGUF if it were (wrongly) gated pre-build.
cat > "$WORK/verify-stub.sh" <<'VS'
#!/usr/bin/env bash
case "$1" in
  hf.co/*) echo "FAIL: $1 (raw GGUF, no renderer/template)" >&2; exit 1 ;;
  *) echo "PASS: $1"; exit 0 ;;
esac
VS
chmod +x "$WORK/verify-stub.sh"
Q35_TAG="hf.co/mradermacher/Qwen3.5-4B-heretic-2.0-GGUF:Q4_K_M"
Q35_SHA="b4d096b902e9768e63dc320a86d6232cd064319c40e9c1ad94751fedd13e7096"
H2B_TAG="hf.co/mradermacher/Huihui-Qwen3.5-2B-abliterated-GGUF:Q4_K_M"
H2B_SHA="aa25eea787afe56a097268f7ed3460cb623e1901d2e89cd2b654cabb42f80636"
GEMMA_TAG="hf.co/llmfan46/gemma-4-E4B-it-ultra-uncensored-heretic-GGUF:Q4_K_M"
GEMMA_SHA="f9dbbe3bdf396f65aec4e801516a1b868a510d96225417a8aa06763e3c5b97dc"
ENV3="$WORK/env3"; : > "$ENV3"
if run_pin "$BIN3" "$ENV3" \
      INSTALL_MODELS="floor" \
      PULL_FAIL_TAGS="" \
      SHOW_BLOB_SHA="$Q35_SHA" \
      LIST_TAGS="$Q35_TAG rehearsal-floor:latest" \
      CREATE_LOG="$WORK/create3.log" CP_LOG="$WORK/cp3.log" \
   && grep -q '^OLLAMA_MODEL_FLOOR=rehearsal-floor$' "$ENV3" \
   && grep -q '^OLLAMA_MODEL_FLOOR_DIGEST=sha256:' "$ENV3" \
   && grep -q 'Modelfile.qwen35$' "$WORK/cp3.log" \
   && grep -q 'rehearsal-floor' "$WORK/create3.log"; then
  ok "Scenario 3: FLOOR rung 1 built from Modelfile.qwen35, gated as the built model, digest recorded"
else
  bad "Scenario 3: floor build path regressed"
  printf -- '--- env3 ---\n%s\n--- out ---\n%s\n' "$(cat "$ENV3")" "$(cat "$WORK/pin.out")"
fi

# ---- Scenario 3b: weights blob is not the pinned sha256 -> rung rejected, next rung is built --
ENV3B="$WORK/env3b"; : > "$ENV3B"
if run_pin "$BIN3" "$ENV3B" \
      INSTALL_MODELS="floor" \
      PULL_FAIL_TAGS="" \
      SHOW_BLOB_SHA="$H2B_SHA" \
      LIST_TAGS="$Q35_TAG $H2B_TAG rehearsal-floor" \
      CREATE_LOG="$WORK/create3b.log" CP_LOG="$WORK/cp3b.log" \
   && grep -q '^OLLAMA_MODEL_FLOOR=rehearsal-floor$' "$ENV3B" \
   && grep -q 'Modelfile.qwen35-2b$' "$WORK/cp3b.log" \
   && ! grep -q 'Modelfile.qwen35$' "$WORK/cp3b.log" \
   && grep -q 'not confirmed as the pinned sha256' "$WORK/pin.out"; then
  ok "Scenario 3b: a re-uploaded GGUF (sha256 mismatch) is rejected and the next rung is built"
else
  bad "Scenario 3b: sha256 mismatch was not rejected"
  printf -- '--- env3b ---\n%s\n--- out ---\n%s\n' "$(cat "$ENV3B")" "$(cat "$WORK/pin.out")"
fi

# ---- Scenario 3c: the Qwen3-2507 rung still gets its template graft (Modelfile.floor) --
ENV3C="$WORK/env3c"; : > "$ENV3C"
if run_pin "$BIN3" "$ENV3C" \
      INSTALL_MODELS="floor" \
      PULL_FAIL_TAGS="$Q35_TAG $H2B_TAG" \
      SHOW_BLOB_SHA="b1324e2f1bd2e0610d591f54f93e38d90b187f69d1f215f4cace349eade678d7" \
      LIST_TAGS="hf.co/mradermacher/Huihui-Qwen3-4B-Instruct-2507-abliterated-GGUF:Q4_K_M rehearsal-floor" \
      CREATE_LOG="$WORK/create3c.log" CP_LOG="$WORK/cp3c.log" \
   && grep -q '^OLLAMA_MODEL_FLOOR=rehearsal-floor$' "$ENV3C" \
   && grep -q 'Modelfile.floor$' "$WORK/cp3c.log"; then
  ok "Scenario 3c: FLOOR rung 3 (Qwen3-4B-2507) is still grafted to rehearsal-floor via Modelfile.floor"
else
  bad "Scenario 3c: the Qwen3-2507 graft regressed"
  printf -- '--- env3c ---\n%s\n--- out ---\n%s\n' "$(cat "$ENV3C")" "$(cat "$WORK/pin.out")"
fi

# ---- Scenario 4: a PASSING gate that prints to stdout must not leak into the pinned tag --
# resolve_tag's stdout is captured with $(...); the gate's PASS line must not reach it.
BIN4="$WORK/bin4"; build_path "$BIN4"
make_shim "$BIN4" docker "$(docker_stub_body)"
make_shim "$BIN4" curl "$(curl_stub_body)"
cat > "$WORK/verify-stub.sh" <<'VS'
#!/usr/bin/env bash
echo "PASS: $1 template sane + no reasoning-artifact leak (think=false)"
exit 0
VS
chmod +x "$WORK/verify-stub.sh"
ENV4="$WORK/env4"; : > "$ENV4"
if run_pin "$BIN4" "$ENV4" \
      INSTALL_MODELS="fast,better" \
      PULL_FAIL_TAGS="" \
      SHOW_BLOB_SHA="$GEMMA_SHA" \
      LIST_TAGS="evalengine/unbound-e2b:latest $GEMMA_TAG rehearsal-better" \
      CREATE_LOG="$WORK/create4.log" CP_LOG="$WORK/cp4.log" \
   && grep -q '^OLLAMA_MODEL_FAST=evalengine/unbound-e2b:latest$' "$ENV4" \
   && grep -q '^OLLAMA_MODEL_BETTER=rehearsal-better$' "$ENV4" \
   && ! grep -q 'PASS' "$ENV4"; then
  ok "Scenario 4: gate PASS line on stdout does not pollute the pinned tag; Better pins the built model"
else
  bad "Scenario 4: gate stdout leaked into the pinned tag"
  printf -- '--- env4 ---\n%s\n--- out ---\n%s\n' "$(cat "$ENV4")" "$(cat "$WORK/pin.out")"
fi

# ---- Scenario 5: the built Better model FAILS the gate on every community rung -> stock rung --
BIN5="$WORK/bin5"; build_path "$BIN5"
make_shim "$BIN5" docker "$(docker_stub_body)"
make_shim "$BIN5" curl "$(curl_stub_body)"
cat > "$WORK/verify-stub.sh" <<'VS'
#!/usr/bin/env bash
case "$1" in
  rehearsal-better) echo "FAIL: $1" >&2; exit 1 ;;
  *) echo "PASS: $1"; exit 0 ;;
esac
VS
chmod +x "$WORK/verify-stub.sh"
ENV5="$WORK/env5"; : > "$ENV5"
if run_pin "$BIN5" "$ENV5" \
      INSTALL_MODELS="better" \
      PULL_FAIL_TAGS="" \
      SHOW_BLOB_SHA="$GEMMA_SHA" \
      LIST_TAGS="$GEMMA_TAG $Q35_TAG rehearsal-better gemma4:e4b" \
      CREATE_LOG="$WORK/create5.log" CP_LOG="$WORK/cp5.log" RM_LOG="$WORK/rm5.log" \
   && grep -q "^OLLAMA_MODEL_BETTER=gemma4:e4b\$" "$ENV5" && grep -q "FAILED the behavioral gate" "$WORK/pin.out" \
   && grep -qx 'rehearsal-better' "$WORK/rm5.log"; then
  ok "Scenario 5: a gate FAIL on the built Better model removes it and falls through to the stock rung"
else
  bad "Scenario 5: no stock fallback when the built Better model fails the gate"
  printf -- '--- env5 ---\n%s\n--- out ---\n%s\n' "$(cat "$ENV5")" "$(cat "$WORK/pin.out")"
fi

# ---- Scenario 6: BETTER_FIRST_RUNG tries the opt-in rung before the ladder's own first rung --
printf '#!/usr/bin/env bash\nexit 0\n' > "$WORK/verify-stub.sh"
ENV6="$WORK/env6"; : > "$ENV6"
if run_pin "$BIN4" "$ENV6" \
      INSTALL_MODELS="better" \
      PULL_FAIL_TAGS="" \
      BETTER_FIRST_RUNG="$Q35_TAG" \
      SHOW_BLOB_SHA="$Q35_SHA" \
      LIST_TAGS="$Q35_TAG $GEMMA_TAG rehearsal-better" \
      CREATE_LOG="$WORK/create6.log" CP_LOG="$WORK/cp6.log" \
   && grep -q '^OLLAMA_MODEL_BETTER=rehearsal-better$' "$ENV6" \
   && grep -q 'Modelfile.qwen35$' "$WORK/cp6.log" \
   && ! grep -q 'Modelfile.gemma-better' "$WORK/cp6.log"; then
  ok "Scenario 6: BETTER_FIRST_RUNG builds the opt-in Qwen3.5 rung ahead of the Gemma rung"
else
  bad "Scenario 6: BETTER_FIRST_RUNG did not put the opt-in rung first"
  printf -- '--- env6 ---\n%s\n--- out ---\n%s\n' "$(cat "$ENV6")" "$(cat "$WORK/pin.out")"
fi

# ---- Scenario 7: FLOOR_FIRST_RUNG on the stock rung is not gated, wherever it sits in the ladder --
cat > "$WORK/verify-stub.sh" <<'VS'
#!/usr/bin/env bash
case "$1" in
  qwen3.5:2b-q4_K_M) echo "FAIL: $1" >&2; exit 1 ;;
  *) echo "PASS: $1"; exit 0 ;;
esac
VS
ENV7="$WORK/env7"; : > "$ENV7"
if run_pin "$BIN3" "$ENV7" \
      INSTALL_MODELS="floor" \
      PULL_FAIL_TAGS="" \
      FLOOR_FIRST_RUNG="qwen3.5:2b-q4_K_M" \
      LIST_TAGS="qwen3.5:2b-q4_K_M" \
      CREATE_LOG="$WORK/create7.log" CP_LOG="$WORK/cp7.log" \
   && grep -q '^OLLAMA_MODEL_FLOOR=qwen3.5:2b-q4_K_M$' "$ENV7"; then
  ok "Scenario 7: the stock rung is exempt from the gate even as FLOOR_FIRST_RUNG"
else
  bad "Scenario 7: the stock rung was gated when put first"
  printf -- '--- env7 ---\n%s\n--- out ---\n%s\n' "$(cat "$ENV7")" "$(cat "$WORK/pin.out")"
fi

# ---- Scenario 8: a failed `ollama create` skips the rung instead of aborting the ladder --
printf '#!/usr/bin/env bash\nexit 0\n' > "$WORK/verify-stub.sh"
ENV8="$WORK/env8"; : > "$ENV8"
if run_pin "$BIN3" "$ENV8" \
      INSTALL_MODELS="floor" \
      PULL_FAIL_TAGS="" \
      FAIL_CREATE=1 \
      SHOW_BLOB_SHA="$H2B_SHA" \
      LIST_TAGS="$H2B_TAG qwen3.5:2b-q4_K_M" \
      CREATE_LOG="$WORK/create8.log" CP_LOG="$WORK/cp8.log" \
   && grep -q '^OLLAMA_MODEL_FLOOR=qwen3.5:2b-q4_K_M$' "$ENV8" \
   && grep -q 'build of .* failed' "$WORK/pin.out"; then
  ok "Scenario 8: a build failure advances to the next rung"
else
  bad "Scenario 8: a build failure aborted the ladder"
  printf -- '--- env8 ---\n%s\n--- out ---\n%s\n' "$(cat "$ENV8")" "$(cat "$WORK/pin.out")"
fi

printf '\n%d passed, %d failed\n' "$PASS" "$FAIL"
[ "$FAIL" -eq 0 ]
