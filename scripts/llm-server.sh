
./build/bin/llama-server \
  -m /mnt/data/llm-models/inkling-2-mini/Inkling-2-Mini-Q8_0.gguf \
  -dev Vulkan0 \
  -ngl 0 \
  -ot '^(output\.weight|blk\.([6-9]|1[01])\.ffn_(gate_up|down)_exps\.weight)$=Vulkan0' \
  -t 4 \
  -tb 8 \
  -b 512 \
  -ub 256 \
  -nkvo \
  --no-op-offload \
  -fa on \
  -c 131072 \
  --parallel 1 \
  --spec-type none \
  --host 127.0.0.1 \
  --port 8080 \
  -lv 5 \
  2>&1 | tee ~/tmp/inkling-server-q8-128k-gtt16.log
 

./build/bin/llama-server \
  -m /mnt/data/llm-models/inkling-2-mini/Inkling-2-Mini-Q8_0.gguf \
  -dev Vulkan0 \
  -ngl 0 \
  -ot '^(output\.weight|blk\.([6-9]|1[01])\.ffn_(gate_up|down)_exps\.weight)$=Vulkan0' \
  -t 4 \
  -tb 8 \
  -b 512 \
  -ub 256 \
  -nkvo \
  --no-op-offload \
  -fa on \
  -c 16384 \
  --parallel 1 \
  --spec-type none \
  --host 127.0.0.1 \
  --port 8080 \
  --no-reasoning-preserve
