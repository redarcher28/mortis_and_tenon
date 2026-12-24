#!/usr/bin/env bash
# 用 vLLM 启动 BrickGPT 纯模型：基线 Llama-3.2-1B-Instruct 加上官方 LoRA。
# 这台机器是 4GB 显存、1 张 GPU，上下文和显存占用按能放下的上限写死。
# Triton 编译 kernel 需要系统级 gcc 和 g++。

export CUDA_VISIBLE_DEVICES=0

vllm serve /home/redarcher/models/Llama-3.2-1B-Instruct \
  --served-model-name llama-3.2-1b-instruct \
  --enable-lora \
  --lora-modules "brickgpt=/home/redarcher/models/BrickGPT" \
  --max-loras 1 \
  --max-lora-rank 32 \
  --dtype bfloat16 \
  --max-model-len 2048 \
  --tensor-parallel-size 1 \
  --gpu-memory-utilization 0.75 \
  --max-num-seqs 1 \
  --enforce-eager \
  --host 127.0.0.1 \
  --port 8000
