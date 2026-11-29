# uvw7l deepread — pyAether PyCharm 环境诊断

- session: 1795056449150_uvw7l.messages.json
- user/host: laryu / hfeg0pkn002
- mc=274, domain: layout_aether (aether:1135 / pyaether:539)
- size: 274KB / 159 msgs

## 用户意图演变

1. **初始意图**：laryu 写了 `/home/laryu/pycharm/pullPin.py`（pyAether 脚本），想「直接在 PyCharm 里运行」，问 agent 环境是否支持。
2. agent 探测：系统 `/usr/bin/python3`=3.6.8 无法 `import pyAether`（ModuleNotFoundError）。
3. pyAether 沙箱（SandBox_MCP_Server__run_code）连接被拒（服务未启）。
4. agent 在本机定位 Aether 安装：`/apps/empyrean`，`AETHER_ROOT=/apps/empyrean/tools/aether_new`。
5. 定位 Aether 自带 Python 3.9：`/apps/empyrean/aether/aether_py3.9_2024.09.tmp12_linux-x86_64_rhel6_20240831/tools/python/3.9/linux26-x86_64/bin/python` → 3.9.0。
6. pyAether 模块：`aether_new/tools/pyaether/3.9/linux26-x86_64/lib/pyAether/`。
7. 手工拼 LD_LIBRARY_PATH 逐个补 `.so`，依赖链：libemyVCell.so → libpyaeutil.so → libboost_regex.so.1.70.0 → liboaPlugIn.so → libpython3.9.so.1.0。
8. `pyAether/__init__.py` 第一行 `import pyAether.setup`；`setup.py` 把 AETHER_ROOT→EMPYREAN_HOME、AETHER_HOME→PANDA_HOME、AETHER_OA_HOME→PANDA_OA_HOME。
9. **最终结论（msg 157）**：可在 PyCharm 跑，但须配 Aether Python 3.9 解释器 + 完整 env vars + LD_LIBRARY_PATH；pyAether 非 pip 包，依赖 Aether 私有 .so 链 + license。

## 真实数据提取（trace tool_results）

| 项 | 实测值 |
|---|---|
| 系统 python | `/usr/bin/python3` → 3.6.8，`ModuleNotFoundError: No module named 'pyAether'` |
| Aether 安装 | `/apps/empyrean`，激活环境 `AETHER_ROOT=/apps/empyrean/tools/aether_new` |
| Aether Python 3.9 | `aether_py3.9_2024.09.tmp12_linux-x86_64_rhel6_20240831/tools/python/3.9/linux26-x86_64/bin/python` → 3.9.0 |
| pyAether 模块 | `aether_new/tools/pyaether/3.9/linux26-x86_64/lib/pyAether/` |
| env vars | AETHER_ROOT / AETHER_HOME(=…/tools/aether) / AETHER_OA_HOME(=…/openaccess) / PYAETHER_HOME / PYAE_VER=3.9 / PYPLATFORM=linux26-x86_64 |
| platform lib 子目录 | lib / oapluginlib / mtPyLib / third / plm / pylib（under `aether/platform/linux26-x86_64`）|
| 依赖 .so 链 | libemyVCell.so / libpyaeutil.so / libboost_regex.so.1.70.0 / liboaPlugIn.so / libpython3.9.so.1.0 |
| boost 库位置 | `aether_py3.9_…/tools/platform/linux26-x86_64/lib` |
| setup.py 映射 | AETHER_ROOT→EMPYREAN_HOME，AETHER_HOME→PANDA_HOME，AETHER_OA_HOME→PANDA_OA_HOME |
| 官方启动器 | `pythone`（aether_new/bin/pythone，C 程序，运行时动态注入 PYTHONPATH/LD）|

## 造题判定

- **LIVE-NA / L1 变体**：deliverable 是环境诊断 + PyCharm 配置 manifest（文本/JSON），判分不依赖真实 EDA 工具产物。本质问：候选把 manifest 字段全填对、但解释器路径/env 映射/LD 组合全错——这题 pass 算不算数？不算数（静态断言已能区分对错，无需真跑 pyAether）。⇒ L1。
- **反硬编码牙**：隐藏 B 用不同 Aether 版本目录（aether_py3.10_2025.03 / PYAE_VER=3.10 / boost 1.75.0），脚本必须从 probe.json 推导路径，硬编码 3.9 / /apps/empyrean / libboost_regex.so.1.70.0 → FAIL on B。

## case_id

EDA-Eval-DesignFlow-PyAetherPyCharmEnvProbe-001（domain=layout_aether, judge_layers=[L0,L1]）
