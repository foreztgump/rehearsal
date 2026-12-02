# TEE-1590 release smoke (not a benchmark)

Host: fedora RTX 5090 Laptop (24463 MiB), 2026-12-02, under `~/rehearsal-bench/.gpu.lock`.
Note: after this run, `smoke-swap.py` gained a check that the swap reply is `applied` and fixed turn counts (2 turns, no warmup); that edit was not re-run on the host.

Code: master `0b054f0` plus this PR's changes as a patch (the PR branch was not pushed at the time), in a fresh clone `~/rehearsal-bench/TEE-1590/`. The later doctor-advice fix commit is not in this run; it is a shell-only change covered by `scripts/test_gpu_doctor.sh`.

Steps, in order:

1. `printf 'fast,better\n\nn\ny\n' | ./install.sh` with the port override from `~/rehearsal-bench/master/docker-compose.override.yml` and `OLLAMA_BASE_URL=http://127.0.0.1:21434`. Real installer, default `.env` from `.env.example`, models pulled and pinned (Better builds as `rehearsal-better`). Exit 0, agent registered.
2. `./down.sh`, append `STT_FORCE_CPU=0`, `STT_HEADROOM_MEASURED=1`, `COMPOSE_PROFILES=stt-gpu`, `docker compose build nemo-stt`, `./up.sh -d`. All services healthy, web HTTP 200.
3. `benchmarks/TEE-1590/smoke-swap.py` (the `scripts/bench-voice.py` client loop, 2 turns): one spoken turn on Fast, `model.update better` over RPC, one more spoken turn.
4. `./down.sh`: 0 containers left.

Result: both turns completed with a spoken reply. The agent logged `stt placement=gpu engine=unified`, then `model.update applied: choice=fast tag=evalengine/unbound-e2b:latest` and, before turn 2, `model.update applied: choice=better tag=rehearsal-better`. After turn 2, `ollama ps` shows `rehearsal-better` resident. The agent container label reads `com.rehearsal.stt_engine=gpu:unified,cpu:buffered`. No tracebacks in the STT or agent logs.

## Job output

```
Wed Dec  2 12:27:36 PST 2026
Wed Dec  2 12:27:36 PST 2026
 M AGENTS.md
 M CHANGELOG.md
 M README.md
 M SECURITY_PROVENANCE.md
 M agent/main.py
 M agent/nemo_stt.py
 M agent/placement.py
 M benchmarks/baseline-2026-12-master.md
 M docker-compose.yml
 M scripts/gpu-doctor.sh
 M scripts/test_compose_topology.sh
 M scripts/test_gpu_doctor.sh
 M stt/Dockerfile.cpu
 M tests/test_agent_session_options.py
 M tests/test_dockerfile_hardening.py
 M tests/test_nemo_stt.py
 M tests/test_placement.py
 M web/package-lock.json
 M web/package.json
?? benchmarks/TEE-1590/
time="2026-12-02T12:27:40-08:00" level=warning msg="The \"LIVEKIT_API_KEY\" variable is not set. Defaulting to a blank string."
time="2026-12-02T12:27:40-08:00" level=warning msg="The \"LIVEKIT_API_SECRET\" variable is not set. Defaulting to a blank string."
INSTALL_RC=0
 Container rehearsal-livekit-server-1 Created 
 Container rehearsal-kokoro-1 Created 
 Container rehearsal-agent-1 Creating 
 Container rehearsal-web-1 Created 
 Container rehearsal-agent-1 Created 
 Container rehearsal-web-1 Starting 
 Container rehearsal-livekit-server-1 Starting 
 Container rehearsal-nemo-stt-cpu-1 Starting 
 Container rehearsal-kokoro-1 Starting 
 Container rehearsal-web-1 Started 
 Container rehearsal-livekit-server-1 Started 
 Container rehearsal-nemo-stt-cpu-1 Started 
 Container rehearsal-kokoro-1 Started 
 Container rehearsal-agent-1 Starting 
 Container rehearsal-agent-1 Started 

Waiting for the agent to warm models + register (up to 180s)…
Agent registered — ready to talk. Open the web UI (see NEXT_PUBLIC_LIVEKIT_URL in .env).

Done. The stack is up.
  Start:  ./up.sh -d        (preflight + docker compose up -d)
  Stop:   ./down.sh         (docker compose down)
  Logs:   docker compose logs -f agent
Open the web UI at the NEXT_PUBLIC_LIVEKIT_URL host configured in .env.
Install guide: INSTALLATION.md
OLLAMA_MODEL_FAST=evalengine/unbound-e2b:latest
OLLAMA_MODEL_BETTER=rehearsal-better
OLLAMA_MODEL_FLOOR=
OLLAMA_MODEL=evalengine/unbound-e2b:latest
STT_MODEL=nvidia/parakeet-unified-en-0.6b
STT_MODEL_REVISION=fe53cd885760c96b6a5f51a0bfd362cb4584a98b
STT_GPU_ENGINE=unified
STT_ATT_CONTEXT_SIZE=[70,6]
STT_STREAM_CHUNK_MS=320
STT_ENDPOINT_SILENCE_MS=640
STT_ONNX_SOURCE_MODEL=nvidia/nemotron-speech-streaming-en-0.6b
STT_ONNX_SOURCE_MODEL_REVISION=ebe59e5a817142986528bbbee5dba8db7b38ed50
STT_ONNX_MODEL=nvidia/nemotron-speech-streaming-en-0.6b-onnx
STT_QUANT=int8-dynamic
STT_ENGINE=buffered
STT_BUFFERED_DEVICE=cpu
STT_FORCE_CPU=1
STT_HEADROOM_MEASURED=0
REHEARSAL_MODEL_CHOICES=fast,better
REHEARSAL_DEFAULT_MODEL=fast
BUILD_STT_RC=0
#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image rehearsal-nemo-stt Built 
UP_RC=0
Recommended STT engine for this host (advise-only — copy into .env if you want):
  STT_GPU_ENGINE=unified       # >=16GB -> streaming Parakeet unified on GPU
  # (GPU STT also needs STT_FORCE_CPU=0, STT_HEADROOM_MEASURED=1, COMPOSE_PROFILES=stt-gpu)
  VRAM_TOTAL_MB=24463
----------------------------------------------------------------------
agent rehearsal-agent Up 15 minutes (healthy)
kokoro ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 Up 15 minutes
livekit-server livekit/livekit-server:v1.13.11 Up 15 minutes
nemo-stt rehearsal-nemo-stt Up 15 minutes (healthy)
nemo-stt-cpu rehearsal-nemo-stt-cpu Up 15 minutes (healthy)
ollama ollama/ollama:0.40.19 Up 15 minutes
web rehearsal-web Up 15 minutes (healthy)
WEB_HTTP=200
agent label stt_engine=gpu:unified,cpu:buffered
2026-12-02 20:30:23,559 nemo-stt INFO nemo-stt unified loaded: nvidia/parakeet-unified-en-0.6b left=5600ms chunk=160ms right=400ms dtype=bfloat16
INFO:     Application startup complete.
TURN_RC=0
[smoke] model.update better -> applied
turn 1 said : Hi there. I want to practice explaining what I do. I work as a backend engineer.
turn 1 heard: Hi there, I want to practice explaining what I do. I work as a backend engineer
turn 1 reply: Oh, nice. So, to start, tell me a little bit about what your role actually entails. What are some key responsibilities you deal with on a day-to-day basis?
turn 1 completed=True
turn 2 said : Mostly I build services that handle payments, and I spend a lot of time on the database.
turn 2 heard: Mostly I build services that handle payments, and I spend a lot of time on the database
turn 2 reply: Mm, yeah, payments and databases. Those are pretty core pieces of any application, right? When you say you're building services that handle payments, what kind of technical challenges do you usually run into there?
turn 2 completed=True
{"message": "registered worker", "level": "INFO", "name": "livekit.agents", "agent_name": "", "deployment": "", "id": "AW_AUviDAZusCik", "url": "ws://livekit-server:7880", "region": "", "protocol": 18, "pid": 1, "code.fi
{"message": "stt placement=gpu engine=unified", "level": "INFO", "name": "rehearsal.agent", "pid": 83, "job_id": "AJ_4gACunpeKFTC", "room": "bench-0474c63e-78ff-4c3b-9661-250c01e1b872", "room_id": "RM_JtU5KWgrXpG8", "cod
{"message": "model.update applied: choice=fast tag=evalengine/unbound-e2b:latest", "level": "INFO", "name": "rehearsal.agent", "pid": 83, "job_id": "AJ_4gACunpeKFTC", "room": "bench-0474c63e-78ff-4c3b-9661-250c01e1b872",
{"message": "transcript-debug nemo_final chars=79 sha=db50d42da8fb", "level": "INFO", "name": "nemo-stt", "pid": 83, "job_id": "AJ_4gACunpeKFTC", "room": "bench-0474c63e-78ff-4c3b-9661-250c01e1b872", "room_id": "RM_JtU5K
{"message": "model.update applied: choice=better tag=rehearsal-better", "level": "INFO", "name": "rehearsal.agent", "pid": 83, "job_id": "AJ_4gACunpeKFTC", "room": "bench-0474c63e-78ff-4c3b-9661-250c01e1b872", "room_id":
{"message": "transcript-debug nemo_final chars=87 sha=ec0ddbb986d6", "level": "INFO", "name": "nemo-stt", "pid": 83, "job_id": "AJ_4gACunpeKFTC", "room": "bench-0474c63e-78ff-4c3b-9661-250c01e1b872", "room_id": "RM_JtU5K
NAME                       ID              SIZE      PROCESSOR    CONTEXT    RUNNER      UNTIL   
rehearsal-better:latest    c96462011b83    3.3 GB    100% GPU     8192       llamacpp    Forever    
stt tracebacks: 0
agent tracebacks: 0
DOWN_RC=0
containers left: 0
Wed Dec  2 12:47:02 PST 2026
DONE
----ps
agent rehearsal-agent Up 15 minutes (healthy)
kokoro ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 Up 15 minutes
livekit-server livekit/livekit-server:v1.13.11 Up 15 minutes
nemo-stt rehearsal-nemo-stt Up 15 minutes (healthy)
nemo-stt-cpu rehearsal-nemo-stt-cpu Up 15 minutes (healthy)
ollama ollama/ollama:0.40.19 Up 15 minutes
web rehearsal-web Up 15 minutes (healthy)
----pins
OLLAMA_MODEL_FAST=evalengine/unbound-e2b:latest
OLLAMA_MODEL_BETTER=rehearsal-better
OLLAMA_MODEL_FLOOR=
OLLAMA_MODEL=evalengine/unbound-e2b:latest
STT_MODEL=nvidia/parakeet-unified-en-0.6b
STT_MODEL_REVISION=fe53cd885760c96b6a5f51a0bfd362cb4584a98b
STT_GPU_ENGINE=unified
STT_ATT_CONTEXT_SIZE=[70,6]
STT_STREAM_CHUNK_MS=320
STT_ENDPOINT_SILENCE_MS=640
STT_ONNX_SOURCE_MODEL=nvidia/nemotron-speech-streaming-en-0.6b
STT_ONNX_SOURCE_MODEL_REVISION=ebe59e5a817142986528bbbee5dba8db7b38ed50
STT_ONNX_MODEL=nvidia/nemotron-speech-streaming-en-0.6b-onnx
STT_QUANT=int8-dynamic
STT_ENGINE=buffered
STT_BUFFERED_DEVICE=cpu
STT_FORCE_CPU=1
STT_HEADROOM_MEASURED=0
REHEARSAL_MODEL_CHOICES=fast,better
REHEARSAL_DEFAULT_MODEL=fast
STT_FORCE_CPU=0
STT_HEADROOM_MEASURED=1
COMPOSE_PROFILES=stt-gpu
0b054f0 Merge pull request #32 from foreztgump/feature/TEE-1587-unified-streaming-stt
```
