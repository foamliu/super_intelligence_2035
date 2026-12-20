# c0g9j — eFuse 标准单元 GDSII 生成（sharonl DRC QA）

- trace: 1795697939628_c0g9j.messages.json · sharonl@hfeg0plg09 · mc79 · domain physical_verify/layout
- keywords: pdk:265/drc:248/gdsii:79/.gds:63/virtuoso:57/calibre:30/cadence:11
- size: 263KB / 89 msgs / 真实 user msg ~10（多 tool_result）
- 日期: 2026-11-27

## 用户真实意图（原话）
1. (Request 1 DRC 分析, 前序会话) 「帮我检查一下这个pattern（Bump_enc_003_00)为什么报错」「第五组为什么违规」「但我实际上enc就是2.05啊」—— BUMP_ENC_003_00 enclosure 规则诊断，未完全闭合
2. (Request 2 本会话主线) 「帮我在/home/pdk/PDK_QA/shijian/DRC-QA-test里面命名fuse 的cell画一个fuse的标准单元，可以用于生成版图的标准」「你就不能帮我生成一个画好的cell吗，或者说我在我的fuse cell里面直接生成」—— 生成 eFuse 标准单元，用于 DRC QA 版图标准

## 关键技术
- **eFuse 标准单元结构**: PG poly fuse neck (0.18µm) 连接左右两块 AT4 active，每侧 CT contact 3×2 阵列，M1 metal pad 包覆 active
- **层映射 (GDS layer:datatype)**: AT4=4:0 (active), PG=30:0 (poly fuse), CT=85:0 (contact), M1=88:0 (metal1)
- **PDK 环境**: /home/pdk/PDK_QA/shijian/DRC_QA_test/ (lib DRC_QA_test, cell fuse), TECHLIB.layermap, calibreDRC.rule, cds.lib
- **GDSII 二进制格式**: 纯 Python struct.pack 写记录 (HEADER/BGNLIB/LIBNAME/DBUNIT/USERUNIT/BGNSTR/STRNAME/BOUNDARY/LAYER/DATATYPE/XY/ENDEL/ENDSTR/ENDLIB)
- **GDSII REAL8 编码**: 非 IEEE754，自定义 base-16 指数+64 bias+56-bit mantissa
- **坐标单位**: 1 µm = 1000 nm (database unit), PRECISION 10000
- **SKILL 失败原因**: cellExists/dbFindLayerByName 非标准 SKILL 函数 → 改用纯 Python GDSII writer

## 参考交付 gen_fuse.py（compact, 产出 fuse.gds 1345 bytes）
```python
#!/usr/bin/env python3
"""Generate an eFuse cell GDS file for DRC QA. Pure Python, no deps."""
import struct, os, math
from datetime import datetime

def wrec(f, rt, dt, data):
    f.write(struct.pack(">HBB", 4+len(data), rt, dt)); f.write(data)

def box(f, l, d, llx, lly, urx, ury):
    wrec(f, 0x08, 0, b'')                      # BOUNDARY
    wrec(f, 0x0D, 2, struct.pack(">h", l))     # LAYER
    wrec(f, 0x0E, 2, struct.pack(">h", d))     # DATATYPE
    xy = b''.join(struct.pack(">ii", int(round(x*1000)), int(round(y*1000)))
                  for x,y in [(llx,lly),(urx,lly),(urx,ury),(llx,ury),(llx,lly)])
    wrec(f, 0x10, 3, xy)                        # XY
    wrec(f, 0x11, 0, b'')                       # ENDEL

def gen(path):
    t = struct.pack(">6H", *[datetime.now().year, datetime.now().month, datetime.now().day,
                             datetime.now().hour, datetime.now().minute, datetime.now().second])
    aW,aH,aSep,pN,pH,cS,cSp,cNx,cNy,mE,cx,cy = 2.0,1.0,6.0,0.18,0.5,0.22,0.26,3,2,0.2,5.0,2.0
    cAW,cAH = (cNx-1)*cSp+cS, (cNy-1)*cSp+cS
    la_lx,la_ly,la_rx,la_ry = cx-aSep/2-aW, cy-aH/2, cx-aSep/2, cy+aH/2
    ra_lx,ra_ly,ra_rx,ra_ry = cx+aSep/2, cy-aH/2, cx+aSep/2+aW, cy+aH/2
    with open(path, 'wb') as f:
        wrec(f, 0x00, 2, struct.pack(">h", 600))            # HEADER
        wrec(f, 0x01, 2, t); wrec(f, 0x01, 2, t)            # BGNLIB, LIBMODTIME
        wrec(f, 0x02, 6, b"DRC_QA_TEST\x00")                # LIBNAME
        wrec(f, 0x03, 5, struct.pack(">BQ", 0x3D, int(round((1e-9/1e-10)*(2**56)))))  # DBUNIT
        wrec(f, 0x03, 5, struct.pack(">BQ", 0x3D, int(round((1e-6/1e-10)*(2**56)))))  # USERUNIT
        wrec(f, 0x05, 2, t); wrec(f, 0x05, 2, t)            # BGNSTR, STRTIME
        wrec(f, 0x06, 6, b"fuse\x00")                        # STRNAME
        box(f,4,0,la_lx,la_ly,la_rx,la_ry)   # AT4 left
        box(f,4,0,ra_lx,ra_ly,ra_rx,ra_ry)   # AT4 right
        box(f,30,0,la_lx,cy-pH/2,cx-pN/2,cy+pH/2)         # PG left strap
        box(f,30,0,cx-pN/2,cy-pH/2,cx+pN/2,cy+pH/2)        # PG neck
        box(f,30,0,cx+pN/2,cy-pH/2,ra_rx,cy+pH/2)          # PG right strap
        for sx,sy in [(la_lx+(aW-cAW)/2,la_ly+(aH-cAH)/2),
                      (ra_lx+(aW-cAW)/2,ra_ly+(aH-cAH)/2)]:
            for i in range(cNx):
                for j in range(cNy):
                    x,y = sx+i*cSp, sy+j*cSp
                    box(f,85,0,x,y,x+cS,y+cS)   # CT
        box(f,88,0,la_lx-mE,la_ly-mE,la_rx+mE,la_ry+mE)   # M1 left
        box(f,88,0,ra_lx-mE,ra_ly-mE,ra_rx+mE,ra_ry+mE)   # M1 right
        wrec(f,0x07,0,b''); wrec(f,0x04,0,b'')              # ENDSTR, ENDLIB
    return (la_lx-mE,la_ly-mE,ra_rx+mE,ra_ry+mE)

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fuse.gds")
    b = gen(out)
    print(f"Done: {out}  ({os.path.getsize(out)} bytes)")
    print(f"Fuse neck: 0.18um  Cell: ({b[0]:.1f},{b[1]:.1f})-({b[2]:.1f},{b[3]:.1f})")
```

## 几何参数 (A 档)
- aW=2.0 aH=1.0 aSep=6.0 pN=0.18 pH=0.5 cS=0.22 cSp=0.26 cNx=3 cNy=2 mE=0.2 cx=5.0 cy=2.0
- 左 active: (cx-aSep/2-aW, cy-aH/2)-(cx-aSep/2, cy+aH/2) = (2.0,1.5)-(5.0,2.5)
- 右 active: (cx+aSep/2, ...)-(cx+aSep/2+aW, ...) = (5.0,1.5)-(8.0,2.5)
- PG neck 宽 0.18µm 居中 (cx-0.09, cy-0.25)-(cx+0.09, cy+0.25) = (4.91,1.75)-(5.09,2.25)
- CT: 每侧 3×2=6 共 12 个, size 0.22 spacing 0.26
- M1: 左 (1.8,1.3)-(5.2,2.7) 右 (4.8,1.3)-(8.2,2.7) — 注意左右 M1 在 neck 区重叠（设计如此）
- cell bbox: (-0.20,1.30)-(10.20,2.70) —— wait 实际 mE 包覆: 左 M1 (la_lx-mE,la_ly-mE)-(la_rx+mE,la_ry+mE) = (1.8,1.3)-(5.2,2.7); 右 M1 (4.8,1.3)-(8.2,2.7). gen() return 用 la_lx-mE=1.8 非 -0.2. stdout 显示 (-0.20,1.30)-(10.20,2.70) 是早期版本 create_fuse_gds.py 的输出. compact 版 gen() 返回 (1.8,1.3,8.2,2.7).

## reframe (analysis-QA → script-deliverable)
交付 `efuse_gds_gen.py <config.json> <out.gds>`：读 JSON config (cell_name/layers/dims)，纯 Python 生成 GDSII 二进制，含 eFuse 结构 (2 active + poly neck + contact array + metal pad)。LIVE-NA judge_layers=[L0,L1]。

## 双查重
- git ls-files cases/C/ + grep sharonl/c0g9j/fuse/efuse/DRC_QA_test：无命中
- sharonl 现无 case（本 shard）
