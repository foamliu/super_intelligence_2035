# Deepread: 1795501803968_kxveu (via-move GDS + readback verify)

- **User**: e0024852 @ hfhds201
- **mc**: 52 (aether:574/pyaether:69/cellview:56/lvs:38/dbopencv:34/pex:26)
- **83 msgs**, agent=lead

## User intent (4 user turns)
1. "help me delete the information about m1 in via_optim_gds_fixed_v3.py" — edit v3 script
2. "/rundata/lacaa/TV1_FS/simdir/finesim/workdir/e0024852/SRAM_bitcell_DTCO/Bitcell_FS/CH252_FS_guojing" — context path
3. Paste sol diagnostic log showing dbDetachFig FAIL + sol via-move log showing dbMoveFig PASS
4. "对比 sol 和 v3 两个版本的代码" → "验证结论落到 v3 上" → "代码写到/home/e0024852/" → "怎么跑"

## Core task
- pyAether GDS via-move: move V0D/drawing shapes by offset (0.0001μm, 0) in CH252_HD_Bitcell_FS_pin.gds
- sol version works: aeCreateLib→dbGdsIn→dbOpenCV(mode=a)→dbMoveFig→verify counts→dbGdsOut(fromMemory=True)→readback verify→PASS
- v3 version fails: uses dbDetachFig which returns False (broken API)
- User wants v3 fixed to match sol's working approach

## Case synthesis
- **Case ID**: EDA-Eval-DesignFlow-ViaMoveGdsVerify-001 (layout_aether, L1)
- **Approach**: Mock pyAether validates script structure (14 assertions)
- **A fixture**: via_move_spec_A.json (V0D layer, offset 0.0001μm, 1 shape)
- **B fixture**: via_move_spec_B.json (V1M layer, offset -0.0002/0.0001μm, 2 shapes — anti-hardcode)
- **Negatives**: empty_shell/print_expected/core_deleted/uses_dbDetachFig (4, all FAIL)
- **Self-verify**: ref solve.py PASS on B, 4 neg all FAIL
