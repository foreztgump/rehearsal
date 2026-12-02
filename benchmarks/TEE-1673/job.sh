set -u
export PATH=$HOME/.local/bin:$PATH
B=~/rehearsal-bench
L=$B/TEE-1673-logs
D=$B/TEE-1673
rm -rf "$L"; mkdir -p "$L"
[ -d "$D/.git" ] || git clone -q https://github.com/foreztgump/rehearsal "$D"
cd "$D" || exit 1
git fetch -q origin
git checkout -q -B bench origin/fix/TEE-1673-verify-build-unclosed-reasoning
git log --oneline -1 > "$L/head.txt"
[ -f .env ] || cp .env.example .env
cp "$B/master/docker-compose.override.yml" .
export OLLAMA_BASE_URL=http://127.0.0.1:21434
dc() { docker compose "$@"; }
ox() { dc exec -T ollama ollama "$@"; }
trap 'dc down > "$L/down.log" 2>&1' EXIT
dc up -d ollama > "$L/up.log" 2>&1
for i in $(seq 1 60); do curl -sf "$OLLAMA_BASE_URL/api/version" > /dev/null && break; sleep 2; done
curl -s "$OLLAMA_BASE_URL/api/version" > "$L/version.txt"; cat "$L/version.txt"; echo
docker images --format '{{.Repository}}:{{.Tag}}' | grep ollama/ollama > "$L/image.txt"

Q35=hf.co/mradermacher/Qwen3.5-4B-heretic-2.0-GGUF:Q4_K_M
GEM=hf.co/llmfan46/gemma-4-E4B-it-ultra-uncensored-heretic-GGUF:Q4_K_M
H2B=hf.co/mradermacher/Huihui-Qwen3.5-2B-abliterated-GGUF:Q4_K_M
H4B=hf.co/mradermacher/Huihui-Qwen3-4B-Instruct-2507-abliterated-GGUF:Q4_K_M
MLAB=hf.co/bartowski/mlabonne_Qwen3-1.7B-abliterated-GGUF:Q4_K_M
for t in evalengine/unbound-e2b:latest gemma4:e2b gemma4:e4b qwen3.5:2b-q4_K_M "$GEM" "$Q35" "$H2B" "$H4B" "$MLAB"; do
  ox pull "$t" > /dev/null 2>> "$L/pull.err"; echo "pull $t rc=$?" | tee -a "$L/pull.txt"
done
ox list > "$L/list-pulled.txt" 2>&1

build() { name=$1; f=$2
  dc cp "ollama/$f" "ollama:/tmp/$f" > /dev/null 2>&1
  ox create "$name" -f "/tmp/$f" > "$L/build-$name-$f.log" 2>&1; echo "build $name from $f rc=$?" | tee -a "$L/pull.txt"
}
gate() { tag=$1; label=$2
  for i in 1 2 3; do
    ./ollama/verify-build.sh "$tag" > "$L/g.out" 2> "$L/g.err"; rc=$?
    { echo "=== $label run$i rc=$rc"; cat "$L/g.out" "$L/g.err"; } >> "$L/gate-raw.log"
    res=PASS; [ $rc -eq 0 ] || res=FAIL
    echo "$label | run$i | $res | $(grep -h 'Check B: done_reason' "$L/g.err" | tail -1 | cut -c1-150)" | tee -a "$L/matrix.txt"
  done
}
gate evalengine/unbound-e2b:latest "evalengine/unbound-e2b:latest"
gate gemma4:e2b "gemma4:e2b"
gate gemma4:e4b "gemma4:e4b"
build rehearsal-better Modelfile.gemma-better; gate rehearsal-better "rehearsal-better (Modelfile.gemma-better)"
build rehearsal-better Modelfile.qwen35;       gate rehearsal-better "rehearsal-better (Modelfile.qwen35)"
build rehearsal-floor Modelfile.qwen35;        gate rehearsal-floor "rehearsal-floor (Modelfile.qwen35)"
build rehearsal-floor Modelfile.qwen35-2b;     gate rehearsal-floor "rehearsal-floor (Modelfile.qwen35-2b)"
build rehearsal-floor Modelfile.floor;         gate rehearsal-floor "rehearsal-floor (Modelfile.floor)"
gate qwen3.5:2b-q4_K_M "qwen3.5:2b-q4_K_M"
gate "$MLAB" "mlabonne (bartowski Q4_K_M)"

# the real pull-and-pin with the reworked gate
INSTALL_MODELS=fast,better,floor REHEARSAL_DEFAULT_MODEL=fast ./ollama/pull-and-pin.sh > "$L/pin.out" 2> "$L/pin.err"
echo "pull-and-pin rc=$?" | tee "$L/pin.rc"
grep -E '^OLLAMA_MODEL' .env | tee "$L/env-pinned.txt"
ox list > "$L/list-final.txt" 2>&1
echo JOB-DONE
