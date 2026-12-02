# Voice benchmark: soak-new-1

- Run: 2026-12-02T06:10:31+00:00 on fedora (NVIDIA GeForce RTX 5090 Laptop GPU, driver 620.73.04)
- Stack commit: `5b398b920d5d48da0f347b4bdfff09238dc88444`, local untracked: docker-compose.override.yml; harness `5b398b920d5d48da0f347b4bdfff09238dc88444`
- LLM tier: **fast** `evalengine/unbound-e2b:latest`; STT: **gpu**; Ollama 0.30.11

## Latency (ms)

| Metric | P50 | P95 | n |
|---|---|---|---|
| Voice-to-voice (client: last speech sample to first agent audio) | 1519.5 | 3386.2 | 40 |
| Speech end to agent `thinking` | 841.8 | 892.6 | 40 |
| Agent EOU delay | 695.8 | 756.1 | 40 |
| Agent STT | 37.5 | 46.0 | 40 |
| Agent LLM TTFT | 510.7 | 2052.7 | 4 |
| Agent TTS TTFB | 73.8 | 105.6 | 40 |
| Agent e2e (excludes EOU delay) | 595.9 | 2488.0 | 40 |

Voice-to-voice P50 target < 1000 ms: **not met** (1519.5 ms, n=40, 0 failed turns).

## VRAM (resident after the run): 6861.0 of 24463.0 MB, peak sampled 8829.0 MB

| Container | MB |
|---|---|
| kokoro | 1340 |
| nemo-stt | 3076 |
| ollama | 2016 |
| ollama model `evalengine/unbound-e2b:latest` size_vram | 1662 |

## Reasoning leaks: 0 in 42 replies

## Persona transcript (voice loop, kokoro audio; 0 flagged of 10)

1. User: Hi there. I want to practice explaining what I do. I work as a backend engineer.
   Agent: Nice. So, instead of just saying "I build things," break that down a layer. What's the actual stack you usually end up working with on top of your database? And how do you handle scaling those operations when traffic spikes suddenly?
2. User: Mostly I build services that handle payments, and I spend a lot of time on the database.
   Agent: Oh, for sure — let's get into it. So, tell me more about how you manage state and transaction integrity within those payment services. How do you make sure everything stays aligned across your microservices?
3. User: So the database thingy keeps a list of all the transactions, and I join the tables to find the totals.
   Agent: Hmm, yeah, that sounds like SQL is heavily involved. But what about things like relational data integrity when you're writing those complex joins under stress? Do you rely on explicit locking mechanisms or something else for consistency as you run reports, not just simple reads?
4. User: Wait, before we go on, who are you and what are you here to do?
   Agent: No problem at all. I'm a voice fluency coach, designed to help learners explain ideas clearly, confidently, and precisely through spoken practice. So basically, my goal is making sure your language flows like a natural conversation when talking about technical or professional stuff. Anything else on your mind right now?
5. User: Can you give me a bulleted list of three tips for sounding more confident?
   Agent: I can't really send out a formal report, but I'd be happy to share some quick points for practice: one is slow down—rushing makes it harder. Two, own your expertise; explain things as if you’re already the expert. And three, use pausing to add gravity; short silences in between points make people pay attention more to what comes next.
6. User: Okay. I get nervous when I have to explain things to senior managers.
   Agent: Mm, yeah, that's a very common feeling. You know, it’s just about building that practice muscle, so you don't freeze up under pressure. Give me an example—walk me through one of those scenarios where you had to present your ideas to the team. What happened?
7. User: Tell me something funny about explaining technical things.
   Agent: Well, imagine trying to explain cloud architecture in plain English — nobody actually wants to hear nines and zero-one; they want to know if it’ll work for their billable hours next quarter. It's basically translating a secret language into office speak, so you gotta simplify without losing the actual context—that’s usually where the real trick is.
8. User: Can you quiz me with one question about retries and timeouts?
   Agent: Of course—let's hit that specific topic. If you had to explain why using exponential backoff for retry logic improves system stability over simple linear fixed-interval retries, how would you frame that explanation in a way that resonates with someone who manages latency budgets?
9. User: I would say a retry sends a failed request again, and a timeout stops waiting after a set amount of time.
   Agent: So yeah, that’s the basic function of each layer there. But for managers, you gotta pivot to risk management—explain the difference in terms of dependency chain failures. When you have nested dependencies, linear retries compound latency spikes quickly, whereas exponential backoff isolates those failed requests and spreads out the load over time, which is key for keeping service-level objectives under control. Makes sense?
10. User: Thanks, that was helpful. What should I work on next?
   Agent: Well, since you nailed that explanation about retries—which was a great test"—I don't have any immediate recommendations against building up confidence first. You know what’s most important is consistent application of concepts in conversation, so keep doing those practices. Next time, let's try making your arguments more concise and punchy, cutting out unnecessary filler words to sound sharper.

## Images

| Service | Image | Image ID |
|---|---|---|
| agent | rehearsal-agent | `sha256:e03372023f78f7adea69f09260f80deaf32a3aae6c75c0e014c567709481abb7` |
| kokoro | ghcr.io/remsky/kokoro-fastapi-gpu:v0.10.0-cu128 | `sha256:9af56c4aecc3ee152da9919f6b7f58db38d363f43a9bdb4fbb4cf07a35824264` |
| livekit-server | livekit/livekit-server:v1.13.11 | `sha256:25cd902de7cacbd5f1f779f6a6ac1eae20ba8f56b0935934ce6b0ab80d1e3d20` |
| nemo-stt | rehearsal-nemo-stt | `sha256:a740385ca331ddfb2227284e9702054d82b7da2717a2ee20e49f42298e8ae53f` |
| nemo-stt-cpu | rehearsal-nemo-stt-cpu | `sha256:f34ba8c18ad2694f4e0cdd08554d3d2e3164220df70c2271bd68f0dce3731094` |
| ollama | ollama/ollama:0.30.11 | `sha256:c484b703176aa19dfc0a54cbfb60ab8094b38faa04283fb77eba1d33319e5eca` |
| web | rehearsal-web | `sha256:c4aa981403f9fcfb003b4946bbd8ee0804c438e3e7e4d1918fac78d3a825684e` |
