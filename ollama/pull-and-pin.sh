#!/usr/bin/env bash
#
# pull-and-pin.sh — resolve BOTH response-model tags via per-model fallback
# ladders and pin them.
#
# Runs each model's decision ladder against the running ollama container, then
# writes the winning tags to .env so the rest of the stack consumes resolved tags
# (no hardcoded gemma tag anywhere else). Three named ladders (first rung that pulls
# AND appears in `ollama list` wins):
#
#   FAST_LADDER  (pins OLLAMA_MODEL_FAST — the picker default, LLM-02):
#     1. evalengine/unbound-e2b:latest   uncensored on-device Gemma 4 E2B finetune
#     2. gemma4:e2b                       stock E2B fallback rung (LLM-05 fallback)
#
#   BETTER_LADDER (pins OLLAMA_MODEL_BETTER — the "more thoughtful" option):
#     1. hf.co/llmfan46/gemma-4-E4B-it-ultra-uncensored-heretic-GGUF:Q4_K_M
#          Heretic abliteration of Gemma 4 E4B (Heretic v1.2.0 ARA, 3/100 refusals, KL 0.0076),
#          documented card. Same weights blob as the previous defyma85 tag, whose card was empty.
#     2. hf.co/mradermacher/Qwen3.5-4B-heretic-2.0-GGUF:Q4_K_M
#          Qwen3.5-4B Heretic 2.0. Opt-in: lost the TEE-1588 A/B to rung 1 on latency
#          (agent e2e +11-17%, v2v +4%); BETTER_FIRST_RUNG=<this tag> selects it.
#     3. gemma4:e4b                       stock E4B fallback rung (LLM-05 fallback)
#
#   FLOOR_LADDER (pins OLLAMA_MODEL_FLOOR — the ~6GB tier's small model, v1.2 R2):
#     1. hf.co/mradermacher/Qwen3.5-4B-heretic-2.0-GGUF:Q4_K_M
#          Qwen3.5-4B Heretic 2.0 (~2.7GB); beat the Qwen3-4B-2507 rung on VRAM, persona and
#          agent e2e in the TEE-1588 A/B, and tied it on voice-to-voice.
#     2. hf.co/mradermacher/Huihui-Qwen3.5-2B-abliterated-GGUF:Q4_K_M
#          abliterated Qwen3.5-2B (~1.3GB); the fastest and smallest measured non-leaking rung.
#          FLOOR_FIRST_RUNG=<this tag> makes it the default on a very small card.
#     3. hf.co/mradermacher/Huihui-Qwen3-4B-Instruct-2507-abliterated-GGUF:Q4_K_M
#          abliterated Qwen3-4B-Instruct-2507 (~2.5GB), the pre-TEE-1588 rung — NON-thinking by
#          construction. NB: its GGUF's bundled Ollama template is broken, so it is rebuilt with
#          the correct Qwen3-2507 template (ollama/Modelfile.floor).
#     4. qwen3.5:2b-q4_K_M
#          first-party non-abliterated LAST RESORT (operator-accepted; content-filtered, so the
#          persona is no longer the sole guardrail on this tier)
#
# Opt-in: BETTER_FIRST_RUNG / FLOOR_FIRST_RUNG=<a rung's tag> tries that rung before the rest of
# its ladder, e.g. BETTER_FIRST_RUNG=hf.co/mradermacher/Qwen3.5-4B-heretic-2.0-GGUF:Q4_K_M.
#
# A rung that appears in a *_BUILD map below is rebuilt with `ollama create` from its Modelfile
# and the BUILT model is gated and pinned, not the raw GGUF (see build_rung). A rung with an
# ARTIFACT_SHA256 entry is only accepted when the pulled weights blob has that sha256.
#
# OLLAMA_MODEL is ALSO pinned to the resolved Fast tag as a back-compat alias so
# existing readers (warmup.py / vram-validate.sh / kb/distill.py / Modelfile) keep
# working unchanged (RESEARCH §7.3).
#
# Usage:  ./ollama/pull-and-pin.sh
# Env:    OLLAMA_CONTAINER  (default: ollama) — compose service / container name
#         ENV_FILE          (default: .env)   — file the resolved tags are written to
#         INSTALL_MODELS    (default: fast,better,floor) — comma list of which
#                          ladders to run + pin. Only the selected models are pulled.
#         BETTER_FIRST_RUNG, FLOOR_FIRST_RUNG (default: unset) — a rung's tag to try first.
#         REHEARSAL_DEFAULT_MODEL (default: first of INSTALL_MODELS) — which installed
#                          model the OLLAMA_MODEL back-compat alias points at.
set -euo pipefail

readonly FAST_LADDER=(
  "evalengine/unbound-e2b:latest"
  "gemma4:e2b"
)
readonly BETTER_LADDER=(
  "hf.co/llmfan46/gemma-4-E4B-it-ultra-uncensored-heretic-GGUF:Q4_K_M"
  "hf.co/mradermacher/Qwen3.5-4B-heretic-2.0-GGUF:Q4_K_M"
  "gemma4:e4b"
)
# FLOOR_LADDER (pins OLLAMA_MODEL_FLOOR). Every rung but the last is ABLITERATED so the persona
# stays the sole guardrail across tiers (D8); the last is first-party and content-filtered.
readonly FLOOR_LADDER=(
  "hf.co/mradermacher/Qwen3.5-4B-heretic-2.0-GGUF:Q4_K_M"
  "hf.co/mradermacher/Huihui-Qwen3.5-2B-abliterated-GGUF:Q4_K_M"
  "hf.co/mradermacher/Huihui-Qwen3-4B-Instruct-2507-abliterated-GGUF:Q4_K_M"
  "qwen3.5:2b-q4_K_M"
)
# A GGUF whose bundled template, renderer or sampler the engine cannot use as shipped is rebuilt
# with `ollama create` from ollama/<Modelfile>, and the BUILT model is gated and pinned instead of
# the raw GGUF (see build_rung). Maps rung tag -> "<built model name> <Modelfile>"; a rung absent
# from its map is pinned as pulled.
declare -rA FAST_BUILD=()
declare -rA BETTER_BUILD=(
  ["hf.co/llmfan46/gemma-4-E4B-it-ultra-uncensored-heretic-GGUF:Q4_K_M"]="rehearsal-better Modelfile.gemma-better"
  ["hf.co/mradermacher/Qwen3.5-4B-heretic-2.0-GGUF:Q4_K_M"]="rehearsal-better Modelfile.qwen35"
)
declare -rA FLOOR_BUILD=(
  ["hf.co/mradermacher/Qwen3.5-4B-heretic-2.0-GGUF:Q4_K_M"]="rehearsal-floor Modelfile.qwen35"
  ["hf.co/mradermacher/Huihui-Qwen3.5-2B-abliterated-GGUF:Q4_K_M"]="rehearsal-floor Modelfile.qwen35-2b"
  ["hf.co/mradermacher/Huihui-Qwen3-4B-Instruct-2507-abliterated-GGUF:Q4_K_M"]="rehearsal-floor Modelfile.floor"
)
# sha256 of each community GGUF's weights blob (TEE-1588; HF revisions in SECURITY_PROVENANCE.md).
# A rung whose pulled blob differs is rejected, so a re-uploaded quant falls to the next rung
# instead of being pinned unseen. A rung absent here is not checked.
declare -rA ARTIFACT_SHA256=(
  ["hf.co/mradermacher/Qwen3.5-4B-heretic-2.0-GGUF:Q4_K_M"]="b4d096b902e9768e63dc320a86d6232cd064319c40e9c1ad94751fedd13e7096"
  ["hf.co/llmfan46/gemma-4-E4B-it-ultra-uncensored-heretic-GGUF:Q4_K_M"]="f9dbbe3bdf396f65aec4e801516a1b868a510d96225417a8aa06763e3c5b97dc"
  ["hf.co/mradermacher/Huihui-Qwen3.5-2B-abliterated-GGUF:Q4_K_M"]="aa25eea787afe56a097268f7ed3460cb623e1901d2e89cd2b654cabb42f80636"
  ["hf.co/mradermacher/Huihui-Qwen3-4B-Instruct-2507-abliterated-GGUF:Q4_K_M"]="b1324e2f1bd2e0610d591f54f93e38d90b187f69d1f215f4cace349eade678d7"
)
readonly OLLAMA_CONTAINER="${OLLAMA_CONTAINER:-ollama}"
readonly ENV_FILE="${ENV_FILE:-.env}"
readonly INSTALL_MODELS="${INSTALL_MODELS:-fast,better,floor}"
readonly DEFAULT_CHOICE="${REHEARSAL_DEFAULT_MODEL:-}"
# F20 supply chain. OLLAMA_BASE_URL: host-published ollama port, used to read each
# resolved model's manifest digest from /api/tags (models[].digest — Ollama API) so a
# mutable :latest that silently repoints is DETECTABLE (the recorded sha256 changes).
readonly OLLAMA_BASE_URL="${OLLAMA_BASE_URL:-http://127.0.0.1:11434}"
# The per-build behavioral gate (template + thinking-off scan). Overridable so the
# sandbox test can stub it; a missing script degrades to "gate skipped" (WARN), never
# a hard failure — the gate hardens the default path, it must not brick a valid pull.
readonly VERIFY_BUILD_SCRIPT="${VERIFY_BUILD_SCRIPT:-$(dirname "$0")/verify-build.sh}"

# Resolve which ladders to run from INSTALL_MODELS (comma list, order preserved).
# Unknown keys are ignored (defensive — the installer only writes known keys).
should_install() {
  local key="$1"
  case ",${INSTALL_MODELS}," in
    *",${key},"*) return 0 ;;
    *) return 1 ;;
  esac
}

# Run an ollama CLI command inside the model container.
ollama_exec() {
  docker compose exec -T "${OLLAMA_CONTAINER}" ollama "$@"
}

# Pin the resolved tag into ENV_FILE under the given env KEY (replace existing
# "<KEY>=" line, else append). Parameterized so one writer serves every pinned var.
write_resolved_tag() {
  local key="$1" tag="$2"
  if grep -q "^${key}=" "${ENV_FILE}"; then
    sed -i "s|^${key}=.*|${key}=${tag}|" "${ENV_FILE}"
  else
    printf '%s=%s\n' "${key}" "${tag}" >>"${ENV_FILE}"
  fi
}

# Record the manifest digest of a resolved tag under "<KEY>_DIGEST=" in ENV_FILE
# (F20). Reads models[].digest from the ollama /api/tags list (Ollama API) via the
# host-published port and normalizes to a sha256:-prefixed value. A mutable :latest
# tag alone is not a pin — this sha256 is what makes an upstream repoint detectable
# (the recorded digest changes on the next install). Best-effort: if the digest can't
# be read (older ollama / curl unavailable) it WARNs and skips — never blocks a pull.
# For a rebuilt rung it is the local build's digest; repoint detection there is ARTIFACT_SHA256.
record_digest() {
  local key="$1" tag="$2" digest
  digest="$(curl -s "${OLLAMA_BASE_URL}/api/tags" 2>/dev/null | python3 -c '
import sys, json
tag = sys.argv[1]
try:
    models = json.load(sys.stdin).get("models", [])
except Exception:
    sys.exit(0)
for m in models:
    if {m.get("name"), m.get("model")} & {tag, tag + ":latest"}:
        d = m.get("digest") or ""
        if d:
            print(d if d.startswith("sha256:") else "sha256:" + d)
        break
' "${tag}" 2>/dev/null)" || true
  if [ -n "${digest}" ]; then
    write_resolved_tag "${key}_DIGEST" "${digest}"
    echo "recorded ${key}_DIGEST=${digest} in ${ENV_FILE}" >&2
  else
    echo "WARN: could not read manifest digest for ${tag} — ${key}_DIGEST left unset" >&2
  fi
}

# Run the per-build behavioral gate (verify-build.sh) on a COMMUNITY rung before it is
# accepted (F20). Returns 0 to ACCEPT the tag, non-zero to REJECT (caller advances to
# the next ladder rung — the stock fallback). A missing gate script is a SKIP (accept
# with a WARN) so the gate hardens the default path without bricking a valid pull.
# A rebuilt rung is gated as its BUILT model, so a GGUF's broken bundled template is judged
# after the Modelfile fixes it, never before (see resolve_tag).
verify_or_skip() {
  local tag="$1" stock="${2:-}"
  if [ ! -x "${VERIFY_BUILD_SCRIPT}" ]; then
    echo "verify: ${VERIFY_BUILD_SCRIPT} not executable — skipping behavioral gate for ${tag}" >&2
    return 0
  fi
  echo "verify: gating ${tag} via $(basename "${VERIFY_BUILD_SCRIPT}")..." >&2
  # >&2: resolve_tag's stdout is captured as the tag, so the gate's PASS line must not reach it.
  if "${VERIFY_BUILD_SCRIPT}" "${tag}" "${stock}" >&2; then
    return 0
  fi
  echo "verify: ${tag} FAILED the behavioral gate — advancing to the next (stock) rung" >&2
  return 1
}

# Build the rung's model from ollama/<Modelfile> and echo the BUILT name (stdout is the tag).
build_rung() {
  local tag="$1" name="$2" file="$3"
  echo "build: ${tag} via ollama/${file} -> ${name}" >&2
  docker compose cp "ollama/${file}" "${OLLAMA_CONTAINER}:/tmp/${file}" >&2 || return 1
  ollama_exec create "${name}" -f "/tmp/${file}" >&2 || return 1
  echo "${name}"
}

# True when the pulled rung's weights blob has the sha256 in ARTIFACT_SHA256 (or none is pinned).
artifact_matches() {
  local tag="$1" want="${ARTIFACT_SHA256[$1]:-}" modelfile
  [ -n "${want}" ] || return 0
  modelfile="$(ollama_exec show --modelfile "${tag}")" || return 1
  [[ "${modelfile}" == *"sha256-${want}"* ]]
}

# Walk the named ladder (passed by name via a nameref): pull each rung, confirm it
# is present in `ollama list`, and echo the first that resolves. Same per-rung
# pull→confirm-present discipline as the single-model original. "$2" names the
# rung -> build map (see *_BUILD): a rung in it is rebuilt and the built name is echoed.
# "$4", when set, is tried before the ladder's own rungs (BETTER_FIRST_RUNG / FLOOR_FIRST_RUNG).
#
# F20: when "$3" == verify, each rung is additionally run through verify_or_skip AFTER
# it is confirmed present (and built); a gate FAIL advances to the next rung (the stock
# fallback), exactly as verify-build.sh's header prescribes. The LAST rung is treated as
# the operator-accepted stock floor (the ladder's own last rung, wherever BETTER_FIRST_RUNG /
# FLOOR_FIRST_RUNG puts it) and is NOT gated (it is the fallback of last resort).
resolve_tag() {
  local -n rungs="$1" builds="$2"
  local do_verify="${3:-}" first="${4:-}"
  local ladder=() tag pinned spec idx=0 stock="${rungs[-1]}"
  [ -z "${first}" ] || ladder+=("${first}")
  for tag in "${rungs[@]}"; do [ "${tag}" = "${first}" ] || ladder+=("${tag}"); done
  for tag in "${ladder[@]}"; do
    echo "ladder: attempting pull of ${tag}" >&2
    if ollama_exec pull "${tag}" >&2; then
      # Confirm the tag is actually present before pinning it.
      if ollama_exec list | awk '{print $1}' | grep -qxF "${tag}"; then
        if ! artifact_matches "${tag}"; then
          echo "ladder: ${tag} weights not confirmed as the pinned sha256 ${ARTIFACT_SHA256[${tag}]} — next rung" >&2
          idx=$((idx + 1)); continue
        fi
        pinned="${tag}"
        if [ -n "${builds[${tag}]:-}" ]; then
          spec="${builds[${tag}]}"
          if ! pinned="$(build_rung "${tag}" "${spec%% *}" "${spec#* }")"; then
            echo "ladder: build of ${tag} failed — next rung" >&2
            idx=$((idx + 1)); continue
          fi
        fi
        if [ "${do_verify}" = "verify" ] && [ "${tag}" != "${stock}" ]; then
          # Gate community rungs; hand verify-build the next rung as the stock diff.
          if ! verify_or_skip "${pinned}" "${ladder[$((idx + 1))]:-}"; then
            # A rejected build must not stay behind under a name an earlier pin may reference.
            [ "${pinned}" = "${tag}" ] || ollama_exec rm "${pinned}" >&2 || true
            idx=$((idx + 1)); continue
          fi
        fi
        echo "${pinned}"
        return 0
      fi
      echo "ladder: ${tag} pulled but not present in 'ollama list' — next rung" >&2
    else
      echo "ladder: ${tag} did not resolve — next rung" >&2
    fi
    idx=$((idx + 1))
  done
  return 1
}

main() {
  local installed_any=0
  local chosen_default=""
  local default_tag=""
  local first_installed_tag=""   # fallback if the chosen default's ladder fails

  # Determine the chosen default (explicit REHEARSAL_DEFAULT_MODEL if it's in the
  # install set, else the first model in INSTALL_MODELS).
  if [ -n "${DEFAULT_CHOICE}" ] && should_install "${DEFAULT_CHOICE}"; then
    chosen_default="${DEFAULT_CHOICE}"
  else
    chosen_default="${INSTALL_MODELS%%,*}"
  fi

  if should_install "floor"; then
    local floor_tag=""
    if floor_tag="$(resolve_tag FLOOR_LADDER FLOOR_BUILD verify "${FLOOR_FIRST_RUNG:-}")"; then
      write_resolved_tag OLLAMA_MODEL_FLOOR "${floor_tag}"
      echo "pinned OLLAMA_MODEL_FLOOR=${floor_tag} in ${ENV_FILE}"
      record_digest OLLAMA_MODEL_FLOOR "${floor_tag}"
      installed_any=1
      [ -z "${first_installed_tag}" ] && first_installed_tag="${floor_tag}"
      [ "${chosen_default}" = "floor" ] && default_tag="${floor_tag}"
    else
      echo "WARN: no FLOOR_LADDER rung resolved — Floor tier unavailable on this host" >&2
    fi
  fi

  if should_install "fast"; then
    local fast_tag
    if fast_tag="$(resolve_tag FAST_LADDER FAST_BUILD verify)"; then
      write_resolved_tag OLLAMA_MODEL_FAST "${fast_tag}"
      record_digest OLLAMA_MODEL_FAST "${fast_tag}"
      installed_any=1
      [ -z "${first_installed_tag}" ] && first_installed_tag="${fast_tag}"
      [ "${chosen_default}" = "fast" ] && default_tag="${fast_tag}"
      ollama_exec list | grep -F "${fast_tag}" \
        || { echo "FATAL: pinned tag ${fast_tag} not in container 'ollama list'" >&2; exit 1; }
    else
      echo "WARN: no FAST_LADDER rung resolved — Fast tier unavailable on this host" >&2
    fi
  fi

  if should_install "better"; then
    local better_tag
    if better_tag="$(resolve_tag BETTER_LADDER BETTER_BUILD verify "${BETTER_FIRST_RUNG:-}")"; then
      write_resolved_tag OLLAMA_MODEL_BETTER "${better_tag}"
      record_digest OLLAMA_MODEL_BETTER "${better_tag}"
      installed_any=1
      [ -z "${first_installed_tag}" ] && first_installed_tag="${better_tag}"
      [ "${chosen_default}" = "better" ] && default_tag="${better_tag}"
      ollama_exec list | grep -F "${better_tag}" \
        || { echo "FATAL: pinned tag ${better_tag} not in container 'ollama list'" >&2; exit 1; }
    else
      echo "WARN: no BETTER_LADDER rung resolved — Better tier unavailable on this host" >&2
    fi
  fi

  [ "${installed_any}" -eq 1 ] || { echo "FATAL: INSTALL_MODELS selected no valid ladders (all tiers failed to pull)" >&2; exit 1; }

  # If the chosen default's ladder failed, fall back to the first installed model
  # (with a WARN) so a partial install set still boots — never leave .env with a
  # default whose tag is unset (the floor-path landmine).
  if [ -z "${default_tag}" ]; then
    echo "WARN: chosen default ${chosen_default} did not install — falling back to the first installed model" >&2
    default_tag="${first_installed_tag}"
  fi

  # Back-compat alias: point OLLAMA_MODEL at the chosen default's tag (NOT always Fast).
  write_resolved_tag OLLAMA_MODEL "${default_tag}"
  echo "pinned installed set=${INSTALL_MODELS}; OLLAMA_MODEL=${default_tag} in ${ENV_FILE}"
}

main "$@"
