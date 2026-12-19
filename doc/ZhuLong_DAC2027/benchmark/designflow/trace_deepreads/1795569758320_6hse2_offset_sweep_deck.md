# Deepread: 1795569758320_6hse2 — doubletail_nmoslatch offset MC sweep deck gen

- **trace**: jiangbaol / hfeg0pkn005 / 177 msgs / 866KB / [Spice_Agent]
- **domain**: characterization (spice_kw=116)
- **real task**: DDR4 DQ input buffer doubletail_nmoslatch slicer offset MC characterization.
  User (msg[12]): two FineSim testbenches (default prvt + ulvt pulvt input pair XM1/XM2),
  sweep ulvt input pair W to match default offset sigma. Assistant ran FineSim MC 50-pt smoke
  (default sigma≈6.12mV), generated parametrized override subcircuit (dt_sweep_inc.sp) with
  w={W_in} + geometry scaling (ad/as/pd/ps linear, nrs/nrd inverse), sweep TBs per W.
- **extracted subtask**: parametrized override subcircuit + sweep TB deck generation (portable,
  L1 pure text, no EDA binary). SUT writes gen_offset_sweep.py.
- **key teeth**: geometry must be formula (not hardcoded); nrs/nrd inverse (not linear);
  non-input devices verbatim; anti-hardcode-A (B uses XIA/XIB + base_W=8e-6).
- **case**: EDA-Eval-DesignFlow-OffsetSweepDeckGenProduce-001 (cases/B, [L0,L1], 12cond)
