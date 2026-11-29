# Model configurations

Generated from `models.json`. Settings that can change results are listed for every model with published runs. Every model got the same harness settings:

- temperature 0.4, max_tokens 3000 per reply (sent with every request)
- a conversation trimmed to about 11,000 tokens, 25 calls a simulated day, at most 1,500 calls and 12 hours per run
- 90 simulated days on seeds 101, 102, 103

llama.cpp's other sampler settings (top_k, top_p, min_p, penalties) were the server defaults; the full snapshot taken at run time is in `runs/<tree>/<model>/server_props.json` where the server exposed it.

## Axion 1.0 35B (i1-Q6_K)

- **id:** `axion-1.0-35b-q6`; served as `axion-1.0-35b-q6`
- **model:** Axion-1.0-35B (qwen35moe), Axion; quantization i1-Q6_K; 28.5 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Axion-1.0-35B.i1-Q6_K.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** off

## Bonsai 2 27B

- **id:** `bonsai-2-27b`; served as `bonsai-2-27b`
- **model:** Qwen3.8-27B (assumed base; not confirmed by the publisher), Bonsai (PrismML); quantization PrismML low-bit GGUF (about 1.76 bits/weight by file size); 5.95 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `bonsai.gguf`
- **server settings:** ctx = 65536; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; gpu_profile = dual: -ngl all, --split-mode layer, --tensor-split 3,1 over the 3060 Ti and 2060
- **speculative decoding:** off

## Bonsai 2 27B (PTQ1_0 + DFlash2-ft5, 3090)

- **id:** `bonsai-2-27b-3090`; served as `bonsai-2-27b-3090`
- **model:** Qwen3.8-27B (assumed base; not confirmed by the publisher), Bonsai (PrismML); quantization PrismML PTQ1_0 (same weights as the Linux runs); 5.5 GB
- **where:** Windows PC: RTX 3090
- **runtime:** llama.cpp llama-prism-b12128-d7b2896-bin-win-cuda-12.4-x64
- **weights file:** `Ternary-Bonsai-2-27B-PTQ1_0.gguf`
- **server flags:** `-c 16384 -np 1 -fa on -b 256 -ub 128 -ctk q8_0 -ctv q8_0 --jinja --reasoning-budget 768 --no-reasoning-preserve -ngl 99`
- **speculative decoding:** on, `-md Ternary-Bonsai-2-27B-DFlash2-ft5-Q8_0.gguf -ngld 99 --spec-type draft-dflash --spec-draft-n-max 3`

## Bonsai 2 27B (PQ2_0)

- **id:** `bonsai-2-27b-pq2`; served as `bonsai-2-27b-pq2`
- **model:** Qwen3.8-27B (assumed base; not confirmed by the publisher), Bonsai (PrismML); quantization PrismML PQ2_0; 7.2 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Ternary-Bonsai-2-27B-PQ2_0.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM; speculative = DFlash2 drafter Qwen3.8-27B-DFlash2-Q4_K_M.gguf
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** on, `--fit-target 1400 -md Qwen3.8-27B-DFlash2-Q4_K_M.gguf -ngld 99 --spec-type draft-dflash --spec-draft-n-max 4`

## Bonsai 2 4B (PQ2_0 + MTP, 3090)

- **id:** `bonsai-2-4b-pq2`; served as `bonsai-2-4b-pq2`
- **model:** 4B, Bonsai (PrismML); quantization PrismML PQ2_0; 1.2 GB
- **where:** Windows PC: RTX 3090
- **runtime:** llama.cpp llama-prism-b12128-d7b2896-bin-win-cuda-12.4-x64
- **weights file:** `Ternary-Bonsai-2-4B-PQ2_0-MTP-Q8_0.gguf`
- **server flags:** `-c 16384 -np 1 -fa on -b 256 -ub 128 -ctk q8_0 -ctv q8_0 --jinja --reasoning-budget 768 --no-reasoning-preserve -ngl 99`
- **speculative decoding:** on, `--spec-type draft-mtp --spec-draft-n-max 2`

## Bonsai 2 9B (PQ2_0)

- **id:** `bonsai-2-9b-pq2`; served as `bonsai-2-9b-pq2`
- **model:** 9B, Bonsai (PrismML); quantization PrismML PQ2_0; 2.4 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Ternary-Bonsai-2-9B-PQ2_0.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM; speculative = DFlash2 drafter Ternary-Bonsai-2-9B-DFlash2-Q8_0.gguf
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** on, `--fit-target 1400 -md Ternary-Bonsai-2-9B-DFlash2-Q8_0.gguf -ngld 99 --spec-type draft-dflash --spec-draft-n-max 5`

## Claude Haiku 5.5 (claude CLI)

- **id:** `claude-haiku-5.5`; served as `claude-haiku-5-5`
- **model:** Claude Haiku 5.5, Claude (Anthropic); quantization API model
- **where:** Claude Code CLI (`claude -p`) through vbench/claude_endpoint.py
- **runtime:** Claude Code CLI 2.1 (`claude -p`), structured tool-call replies
- **server settings:** effort = medium; temperature_and_max_tokens = not settable through the CLI; the harness values are ignored

## Claude Sonnet 5.5 (claude CLI)

- **id:** `claude-sonnet-5.5`; served as `claude-sonnet-5-5`
- **model:** Claude Sonnet 5.5, Claude (Anthropic); quantization API model
- **where:** Claude Code CLI (`claude -p`) through vbench/claude_endpoint.py
- **runtime:** Claude Code CLI 2.1 (`claude -p`), structured tool-call replies
- **server settings:** effort = medium; temperature_and_max_tokens = not settable through the CLI; the harness values are ignored

## DeepSeek V4.1 Flash

- **id:** `deepseek-v4.1-flash`; served as `deepseek/deepseek-v4.1-flash`
- **model:** DeepSeek V4.1 Flash, DeepSeek; quantization provider-served (not disclosed)
- **where:** OpenRouter API
- **runtime:** OpenRouter, default provider routing
- **server settings:** reasoning = provider default; provider_settings = not visible to the client

## Flint Preview (UD-Q5_K_XL)

- **id:** `flint-preview-q5`; served as `flint-preview-q5`
- **model:** Flint Preview (256x2.1B, 6 active), Flint; quantization Unsloth UD-Q5_K_XL; 29.9 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `flint-UD-Q5_K_XL.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** off

## Gemma 4 E4B HauhauCS (Q8_K_P, 3090)

- **id:** `gemma-4-e4b-hauhaucs`; served as `gemma-4-e4b-hauhaucs`
- **model:** Gemma 4 E4B, Gemma (fine-tune); quantization Q8_K_P; 7.6 GB
- **where:** Windows PC: RTX 3090
- **runtime:** llama.cpp llama-b12360-bin-win-cuda-12.4-x64
- **weights file:** `Gemma-4-E4B-Uncensored-HauhauCS-Aggressive-Q8_K_P.gguf`
- **server flags:** `-c 16384 -np 1 -fa on -b 256 -ub 128 -ctk q8_0 -ctv q8_0 --jinja --reasoning-budget 768 --no-reasoning-preserve -ngl 99`
- **speculative decoding:** off

## gemma4:31b (Ollama)

- **id:** `gemma4-31b`; served as `gemma4-31b`
- **model:** Gemma 4 31B, Gemma; quantization Ollama gemma4:31b default tag (not verified)
- **where:** Windows PC: RTX 3090
- **runtime:** Ollama
- **Ollama model:** `gemma4:31b`
- **server settings:** settings = not visible to the harness (served through a local proxy)

## gpt-oss-20b (Ollama, 3090)

- **id:** `gpt-oss-20b-ollama`; served as `vb-gpt-oss-20b`
- **model:** gpt-oss-20b, gpt-oss (OpenAI); quantization MXFP4 (Ollama); 12.8 GB
- **where:** Windows PC: RTX 3090
- **runtime:** Ollama
- **Ollama model:** `gpt-oss:20b`
- **server settings:** num_ctx = 16384

## Logics SWE Qwen3.6 35B-A3B (Q5_K_M)

- **id:** `logics-swe-qwen3.6-35b-a3b`; served as `logics-swe-qwen3.6-35b-a3b`
- **model:** Qwen3.6-35B-A3B, Qwen (fine-tune); quantization Q5_K_M; 27.0 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Logics-MLLM_Logics-SWE-Qwen3.6-35B-A3B-Q5_K_M.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** off

## Ornith 1.0 9B (Q4_K_M)

- **id:** `ornith-1.0-9b-q4`; served as `ornith-1.0-9b-q4`
- **model:** Ornith-1.0-9B (qwen35), Ornith; quantization Q4_K_M; 5.6 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `ornith-1.0-9b-Q4_K_M.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** off

## Ornith 1.5 35B-A3B (AD Q4_K/IQ4_XS, 3090)

- **id:** `ornith-1.5-35b-a3b-iq4xs`; served as `ornith-1.5-35b-a3b-iq4xs`
- **model:** Ornith-1.5-35B (qwen35moe), Ornith; quantization AD Q4_K / IQ4_XS; 18.7 GB
- **where:** Windows PC: RTX 3090
- **runtime:** llama.cpp llama-b12360-bin-win-cuda-12.4-x64
- **weights file:** `Ornith-1.5-35B-A3B-AD-Q4_K-IQ4_XS.gguf`
- **server flags:** `-c 16384 -np 1 -fa on -b 256 -ub 128 -ctk q8_0 -ctv q8_0 --jinja --reasoning-budget 768 --no-reasoning-preserve -ngl 99`
- **speculative decoding:** off

## Ornith 1.5 35B-A3B (Q3_K_S)

- **id:** `ornith-1.5-35b-a3b-q3`; served as `ornith-1.5-35b-a3b-q3`
- **model:** Ornith-1.5-35B (qwen35moe), Ornith; quantization Q3_K_S; 15.5 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Ornith-1.5-35B-A3B.Q3_K_S.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** off

## Ornith 1.5 35B (Q6_K)

- **id:** `ornith-1.5-35b-q6`; served as `ornith-1.5-35b-q6`
- **model:** Ornith-1.5-35B (qwen35moe), Ornith; quantization Q6_K; 29.2 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Ornith-1.5-35B-Q6_K.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** off

## Ornith 1.5 35B (Q8_0)

- **id:** `ornith-1.5-35b-q8`; served as `ornith-1.5-35b-q8`
- **model:** Ornith-1.5-35B (qwen35moe), Ornith; quantization Q8_0; 37.8 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Ornith-1.5-35B-Q8_0.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** off

## Ornith 1.5 9B (Q4_K_M)

- **id:** `ornith-1.5-9b-q4`; served as `ornith-1.5-9b-q4`
- **model:** Ornith-1.5-9B (qwen35), Ornith; quantization Q4_K_M; 5.8 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Ornith-1.5-9B-Q4_K_M.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM; speculative = MTP (the model's own next-token layers)
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** on, `--spec-type draft-mtp --spec-draft-n-max 2`

## Ornith 1.5 9B (Q6_K)

- **id:** `ornith-1.5-9b-q6`; served as `ornith-1.5-9b-q6`
- **model:** Ornith-1.5-9B (qwen35), Ornith; quantization Q6_K; 7.6 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Ornith-1.5-9B-Q6_K.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM; speculative = MTP (the model's own next-token layers)
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** on, `--spec-type draft-mtp --spec-draft-n-max 2`

## Ornith 1.5 9B (Q8_0)

- **id:** `ornith-1.5-9b-q8`; served as `ornith-1.5-9b-q8`
- **model:** Ornith-1.5-9B (qwen35), Ornith; quantization Q8_0; 9.8 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Ornith-1.5-9B-Q8_0.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM; speculative = MTP (the model's own next-token layers)
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** on, `--spec-type draft-mtp --spec-draft-n-max 2`

## Qwen3 30B-A3B Instruct 2507 (Q4_K_M)

- **id:** `qwen3-30b-a3b-instruct`; served as `qwen3-30b-a3b-instruct`
- **model:** Qwen3-30B-A3B-Instruct-2507, Qwen; quantization Q4_K_M; 18.6 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Qwen3-30B-A3B-Instruct-2507-Q4_K_M.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** off

## Qwen3 30B-A3B Thinking 2507 (Q4_K_M)

- **id:** `qwen3-30b-a3b-thinking`; served as `qwen3-30b-a3b-thinking`
- **model:** Qwen3-30B-A3B-Thinking-2507, Qwen; quantization Q4_K_M; 18.6 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Qwen3-30B-A3B-Thinking-2507-Q4_K_M.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** off

## Qwen3 4B Thinking 2507 (Q4_K_M)

- **id:** `qwen3-4b-thinking`; served as `qwen3-4b-thinking`
- **model:** Qwen3-4B-Thinking-2507, Qwen; quantization Q4_K_M (Ollama); 2.5 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `sha256-3e4cb14174460404e7a233e531675303b2fbf7749c02f91864fe311ab6344e4f`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** off

## Qwen3 Coder 30B-A3B (Q4_K_M)

- **id:** `qwen3-coder-30b-a3b`; served as `qwen3-coder-30b-a3b`
- **model:** Qwen3-Coder-30B-A3B-Instruct, Qwen; quantization Q4_K_M (Ollama); 18.6 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `sha256-1194192cf2a187eb02722edcc3f77b11d21f537048ce04b67ccf8ba78863006a`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** off

## Qwen3 Coder Next (Q4_K_M)

- **id:** `qwen3-coder-next-q4`; served as `qwen3-coder-next-q4`
- **model:** Qwen3-Coder-Next (qwen3next, 512x2.5B), Qwen; quantization Q4_K_M; 48.4 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Qwen3-Coder-Next-Q4_K_M-00001-of-00004.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** off

## Qwen3.5 0.8B (Q8_0)

- **id:** `qwen3.5-0.8b`; served as `qwen3.5-0.8b`
- **model:** Qwen3.5-0.8B, Qwen; quantization Q8_0; 0.8 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Qwen3.5-0.8B-Q8_0.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** off

## Qwen3.5 4B (Q4_K_M)

- **id:** `qwen3.5-4b-q4`; served as `qwen3.5-4b-q4`
- **model:** Qwen3.5-4B, Qwen; quantization Q4_K_M; 2.8 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Qwen3.5-4B-Q4_K_M.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM; speculative = MTP (the model's own next-token layers)
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** on, `--spec-type draft-mtp --spec-draft-n-max 2`

## Qwen3.5 4B (Q6_K)

- **id:** `qwen3.5-4b-q6`; served as `qwen3.5-4b-q6`
- **model:** Qwen3.5-4B, Qwen; quantization Q6_K; 3.6 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Qwen3.5-4B-Q6_K.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM; speculative = MTP (the model's own next-token layers)
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** on, `--spec-type draft-mtp --spec-draft-n-max 2`

## Qwen3.5 9B (Q4_K_M)

- **id:** `qwen3.5-9b-q4`; served as `qwen3.5-9b-q4`
- **model:** Qwen3.5-9B, Qwen; quantization Q4_K_M; 5.9 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Qwen3.5-9B-Q4_K_M.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM; speculative = MTP (the model's own next-token layers)
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** on, `--spec-type draft-mtp --spec-draft-n-max 2`

## Qwen3.6 35B-A3B (Q4_K_M)

- **id:** `qwen3.6-35b-a3b`; served as `qwen3.6-35b-a3b`
- **model:** Qwen3.6-35B-A3B, Qwen; quantization Q4_K_M (Ollama); 21.7 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `sha256-d372de8e934898a59e6ccfabc3368474711384d8f1fd4d22d87a3f0a45400cdc`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** off

## Qwen3.6 35B-A3B (UD-Q5_K_M)

- **id:** `qwen3.6-35b-a3b-q5`; served as `qwen3.6-35b-a3b-q5`
- **model:** Qwen3.6-35B-A3B, Qwen; quantization Unsloth UD-Q5_K_M; 26.5 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Qwen3.6-35B-A3B-UD-Q5_K_M.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** off

## Qwen3.8 27B 0814 (Q4_K_M)

- **id:** `qwen3.8-27b-0814`; served as `qwen3.8-27b-0814`
- **model:** Qwen3.8-27B (0814 release), Qwen; quantization Q4_K_M (Ollama); 16.8 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `sha256-f5f1dd8920d417aac2718b0bda3403da274301efdd6760b4f0f4b864ff2ad57d`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** off

## Qwen3.8-27B HauhauCS (IQ4_XS, 3090 + DFlash2)

- **id:** `qwen3.8-27b-hauhaucs`; served as `qwen3.8-27b-hauhaucs`
- **model:** Qwen3.8-27B, Qwen (fine-tune); quantization IQ4_XS; 14.6 GB
- **where:** Windows PC: RTX 3090
- **runtime:** llama.cpp llama-b12360-bin-win-cuda-12.4-x64
- **weights file:** `Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-IQ4_XS.gguf`
- **server flags:** `-c 16384 -np 1 -fa on -b 256 -ub 128 -ctk q8_0 -ctv q8_0 --jinja --reasoning-budget 768 --no-reasoning-preserve -ngl 99`
- **speculative decoding:** on, `-md Qwen3.8-27B-DFlash2-Q4_K_M.gguf -ngld 99 --spec-type draft-dflash --spec-draft-n-max 5`

## Qwen3.8-27B (UD-IQ1_M)

- **id:** `qwen3.8-27b-iq1m`; served as `qwen3.8-27b-iq1m`
- **model:** Qwen3.8-27B, Qwen; quantization Unsloth UD-IQ1_M; 6.7 GB
- **where:** Linux PC: RTX 3060 Ti + RTX 2060 (layer split), overflow in system RAM
- **runtime:** llama.cpp llama-prism-b12128-d7b2896
- **weights file:** `Qwen3.8-27B-UD-IQ1_M.gguf`
- **server settings:** ctx = 16384; parallel = 1; flash_attn = on; kv_cache = q8_0/q8_0; batch = 256; ubatch = 128; jinja = True; reasoning_budget = 768; reasoning_preserve = False; mmap = False; gpu_offload = -ngl auto --fit-target 300 over both GPUs, the rest in RAM; speculative = DFlash2 drafter Qwen3.8-27B-DFlash2-Q4_K_M.gguf
- **server flags:** `-ctk q8_0 -ctv q8_0 --reasoning-budget 768 --no-reasoning-preserve --load-mode none`
- **speculative decoding:** on, `--fit-target 1400 -md Qwen3.8-27B-DFlash2-Q4_K_M.gguf -ngld 99 --spec-type draft-dflash --spec-draft-n-max 5`

## Qwen3.8-27B (UD-Q4_K_S) control, 3090 + DFlash2

- **id:** `qwen3.8-27b-q4ks`; served as `qwen3.8-27b-q4ks`
- **model:** Qwen3.8-27B, Qwen; quantization Unsloth UD-Q4_K_S; 14.3 GB
- **where:** Windows PC: RTX 3090
- **runtime:** llama.cpp llama-b12360-bin-win-cuda-12.4-x64
- **weights file:** `Qwen3.8-27B-UD-Q4_K_S.gguf`
- **server flags:** `-c 16384 -np 1 -fa on -b 256 -ub 128 -ctk q8_0 -ctv q8_0 --jinja --reasoning-budget 768 --no-reasoning-preserve -ngl 99`
- **speculative decoding:** on, `-md Qwen3.8-27B-DFlash2-Q4_K_M.gguf -ngld 99 --spec-type draft-dflash --spec-draft-n-max 5`

