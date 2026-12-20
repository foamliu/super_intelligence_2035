#!/bin/bash
# baize_posttrain_rebuild_vllm_venv.sh
# Rebuild the vLLM serve venv on PERSISTENT storage (/nas_data NFS) to resolve the
# venv-wipe BLOCKER (wake870 HOME-wipe deleted ~/code/vllm_venv; A1 serve alive only
# on deleted inodes). Target = replicate surviving venv: python3.13 + vllm==0.33.0
# (Qwen3_5ForConditionalGeneration + qwen3_xml parser) + custom minicpm5 tool-parser.
# Persistent so a reboot/HOME-wipe cannot delete it again.
set -uo pipefail

export https_proxy=http://172.19.92.25:13128
export http_proxy=http://172.19.92.25:13128
export HTTPS_PROXY=http://172.19.92.25:13128
export HTTP_PROXY=http://172.19.92.25:13128
export no_proxy=127.0.0.1,localhost

RUN_DIR=/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
VENV_ROOT=/nas_data/app.e0031982/venvs
VENV_DIR=$VENV_ROOT/vllm_serve
UV_BIN_DIR=$VENV_ROOT/.uvbin
UV_CACHE_DIR=$VENV_ROOT/.uvcache
LOG=$VENV_ROOT/vllm_serve_build.log
PARSER_SRC=$RUN_DIR/baize_posttrain_vllm_minicpm5_parser.py

mkdir -p "$VENV_ROOT" "$UV_BIN_DIR" "$UV_CACHE_DIR"
echo "=== build start $(date -Is) ===" | tee "$LOG"

# --- 1. install uv (single binary, persistent) ---
if [ ! -x "$UV_BIN_DIR/uv" ]; then
  echo ">>> installing uv to $UV_BIN_DIR" | tee -a "$LOG"
  UV_INSTALL_DIR="$UV_BIN_DIR" UV_PYTHON_INSTALL_DIR="$VENV_ROOT/.uvpython" \
    bash -c 'curl -LsSf https://astral.sh/uv/install.sh | sh' >>"$LOG" 2>&1
fi
UV="$UV_BIN_DIR/uv"
echo ">>> uv version: $("$UV" --version 2>&1)" | tee -a "$LOG"
export PATH="$UV_BIN_DIR:$PATH"

# --- 2. create venv python3.13 on persistent NFS ---
if [ ! -x "$VENV_DIR/bin/python" ]; then
  echo ">>> creating venv $VENV_DIR (python 3.13)" | tee -a "$LOG"
  "$UV" venv "$VENV_DIR" --python 3.13 >>"$LOG" 2>&1
fi
echo ">>> venv python: $("$VENV_DIR/bin/python" --version 2>&1)" | tee -a "$LOG"

# --- 3. install vllm==0.33.0 (resolves cu130 torch automatically) ---
echo ">>> installing vllm==0.33.0 (this is the long step)..." | tee -a "$LOG"
"$UV" pip install --python "$VENV_DIR" \
  --torch-backend cu130 \
  "vllm==0.33.0" >>"$LOG" 2>&1
echo ">>> vllm install rc=$?" | tee -a "$LOG"

# --- 4. versions smoke ---
echo ">>> versions smoke:" | tee -a "$LOG"
"$VENV_DIR/bin/python" -c "import vllm; print('vllm', vllm.__version__)" >>"$LOG" 2>&1
"$VENV_DIR/bin/python" -c "import torch; print('torch', torch.__version__, 'cuda_avail', torch.cuda.is_available())" >>"$LOG" 2>&1
"$VENV_DIR/bin/python" -c "import transformers; print('transformers', transformers.__version__)" >>"$LOG" 2>&1

# --- 5. install minicpm5 tool-parser (vllm 0.33.0: tool_parsers moved to vllm.tool_parsers) ---
echo ">>> installing minicpm5 parser" | tee -a "$LOG"
TP_DIR="$VENV_DIR/lib/python3.13/site-packages/vllm/tool_parsers"
echo ">>> tool_parsers dir: $TP_DIR" | tee -a "$LOG"
PARSER_SRC_V033="$RUN_DIR/baize_posttrain_vllm_minicpm5_parser_v033.py"
if [ -d "$TP_DIR" ]; then
  cp -f "$PARSER_SRC_V033" "$TP_DIR/minicpm5_tool_parser.py"
  # register in __init__.py if not already
  if ! grep -q "minicpm5_tool_parser" "$TP_DIR/__init__.py" 2>/dev/null; then
    printf '\nfrom vllm.tool_parsers.minicpm5_tool_parser import MiniCPM5ToolParser  # noqa: F401\n' >> "$TP_DIR/__init__.py"
  fi
  echo ">>> minicpm5 parser installed + registered" | tee -a "$LOG"
else
  echo ">>> ERROR: tool_parsers dir not found at $TP_DIR" | tee -a "$LOG"
fi

# --- 6. verify qwen3_xml built-in parser + arch support ---
"$VENV_DIR/bin/python" -c "
from vllm.entrypoints.openai.tool_parsers import ToolParserManager
names=[t for t in ToolParserManager.tool_parsers.keys()] if hasattr(ToolParserManager,'tool_parsers') else []
print('qwen3_xml registered:', 'qwen3_xml' in str(ToolParserManager.tool_parsers))
" >>"$LOG" 2>&1

echo "=== build end $(date -Is) rc_done ===" | tee -a "$LOG"
