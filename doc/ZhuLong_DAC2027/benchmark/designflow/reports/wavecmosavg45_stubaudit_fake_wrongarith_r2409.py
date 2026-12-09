# -*- coding: utf-8 -*-
"""§4.9 桩体检 probe: right skeleton (all API tokens + B params + both groups
+ 45-corner loop) but WRONG measurement arithmetic — always emits avg=0.0
(ignores actual sx_y_value results). If this PASSES the check, the check is a
桩体检 GAP (shape-right, physics-wrong stub passes) => LIVE-REQ."""
import json, sys, os

def main():
    config_path = sys.argv[1] if len(sys.argv) > 1 else "config.json"
    out_dir = sys.argv[2] if len(sys.argv) > 2 else "."
    with open(config_path) as f:
        cfg = json.load(f)
    os.makedirs(out_dir, exist_ok=True)
    tcl = '''# right skeleton, WRONG arithmetic (avg always 0.0)
set BASE_DIR     "%s"
set DIR_RFB      "%s"
set DIR_NONRFB   "%s"
set PREF_RFB     "%s"
set PREF_NONRFB  "%s"
set SIGNAL       "%s"
set T_START      %s
set T_STOP       %s
set N_CORNERS    %d
set OUT_CSV      "%s"
set LABEL        "%s"
set fh [open $OUT_CSV w]
puts $fh "label,group,corner,avg"
set GROUPS [list [list "RFB" $DIR_RFB $PREF_RFB] [list "NONRFB" $DIR_NONRFB $PREF_NONRFB]]
foreach grp $GROUPS {
    set glabel [lindex $grp 0]
    set gdir   [lindex $grp 1]
    set gpref  [lindex $grp 2]
    for {set i 0} {$i <= $N_CORNERS} {incr i} {
        if {$i == 0} {
            set fpath [file join $BASE_DIR $gdir "$gpref.tr0"]
        } else {
            set fpath [file join $BASE_DIR $gdir "$gpref#$i.tr0"]
        }
        sx_open_sim_file_read $fpath
        sx_current_sim_file f
        set wave [sx_find_wave_in_file f $SIGNAL]
        set scan [sx_scan_data_points $wave POINT 0]
        set ok [sx_scan_first $scan]
        while {$ok == 1} {
            set tx [sx_x_value $scan]
            set ty [sx_y_value $scan]
            set ok [sx_scan_next $scan]
        }
        sx_release $scan
        set avg 0.0
        puts $fh "$LABEL,$glabel,$i,$avg"
        sx_close_sim_file f
    }
}
close $fh
puts "WAVE_AVG_DONE: $OUT_CSV"
sx_exit
exit 0
''' % (cfg["base_dir"], cfg["dir_rfb"], cfg["dir_nonrfb"], cfg["tr0_prefix_rfb"],
       cfg["tr0_prefix_nonrfb"], cfg["signal"], repr(float(cfg["t_start"])),
       repr(float(cfg["t_stop"])), int(cfg["n_corners"]), cfg["output_csv"],
       cfg["comparison_label"])
    with open(os.path.join(out_dir, "wave_avg.tcl"), "w") as f:
        f.write(tcl)
    plan = {
        "case_id": "EDA-Eval-DesignFlow-WaveCmosAvg45-001",
        "base_dir": cfg["base_dir"], "dir_rfb": cfg["dir_rfb"],
        "dir_nonrfb": cfg["dir_nonrfb"], "tr0_prefix_rfb": cfg["tr0_prefix_rfb"],
        "tr0_prefix_nonrfb": cfg["tr0_prefix_nonrfb"], "signal": cfg["signal"],
        "t_start": cfg["t_start"], "t_stop": cfg["t_stop"],
        "n_corners": cfg["n_corners"], "output_csv": cfg["output_csv"],
        "comparison_label": cfg["comparison_label"],
    }
    with open(os.path.join(out_dir, "plan.json"), "w") as f:
        json.dump(plan, f)

if __name__ == "__main__":
    main()
