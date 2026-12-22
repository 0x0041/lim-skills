# Sizing a machine for a local agent

Load when the question is whether a machine can run the whole agent on a local model, not only a short chat. Two limits decide: memory for the weights and the context, and the speed of prompt processing (prefill). The second is easy to overlook: in long agent sessions most of the waiting is prefill, not generation.

The numbers in the examples are round and made up to show the arithmetic. Take your own from the steps below.

## 1. Measure your own context

Hermes keeps usage per session in `$HERMES_HOME/state.db`, table `session_model_usage`. Open it read-only:

```bash
sqlite3 "file:$HERMES_HOME/state.db?mode=ro" "
  SELECT (input_tokens + cache_read_tokens + cache_write_tokens) / api_call_count AS tokens_per_call
  FROM session_model_usage WHERE api_call_count > 0 ORDER BY 1;"
```

Take the median and the upper quartile over a couple of weeks. The average within a session hides its end, where the context is largest, so plan with a margin. Look separately at a fresh session: the system prompt, tool schemas and memory set the floor under every call.

## 2. Measure prefill on the machine

Send a prompt of known length (tens of thousands of tokens) to the local server with an output limit of one token and time it: `prefill = prompt tokens / seconds`. Use a new prompt for every run, otherwise the server's prompt cache makes the result look better. Measure at the length you need: the speed often falls as the context grows. A published figure counts only with the same model, quantization, engine and context length.

`time to first token = tokens not in the cache / prefill`

Example: 100,000 tokens at 500 tokens per second is 200 seconds of waiting; at 2,500 it is 40. A server that reuses the unchanged beginning of the prompt pays this in full only when the cache is cold or the beginning changes. Check whether yours does.

## 3. Estimate memory

`footprint = weights + KV cache + about 1 GB of buffers + what macOS and other programs use`

For ordinary attention layers:

`KV bytes = 2 × layers × kv_heads × head_dim × bytes per value × tokens`

`layers`, `num_key_value_heads` and `head_dim` are in the model's `config.json`; bytes per value is 2 for fp16 and about 1 for an 8-bit cache. Example: 32 layers, 8 KV heads, head size 128, fp16, 100,000 tokens: 2 × 32 × 8 × 128 × 2 × 100,000 ≈ 13 GB.

Hybrid models keep a full cache only for part of their layers, and sliding-window layers stop growing at the window size: count each kind separately. Also check the maximum context in `config.json`; a model that does not reach your session size is out whatever the memory.

Keep the whole under about 70% of unified memory.

## 4. Decide

- Memory does not fit at the context you need: the machine does not run the full agent. A harsher quantization shrinks the weights but not the cache.
- Memory fits and the first token takes minutes: usable for unattended work at best, not for a conversation.
- Both fit with a margin: test the model on your real tasks. Fitting says nothing about quality.
- Once memory is sufficient, a faster GPU shortens the wait; more memory does not.
- Neither fits: a separate profile with a short system prompt, basic tools and a small context is the realistic local option.

Before buying hardware for this, run steps 1–3 with the numbers of the machine under consideration.
