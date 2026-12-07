* delay corner ident live probe - SWEEP multi-row
* EDA-Eval-DesignFlow-DelayCornerIdent-001 L2.live check_live deck (r2186 DE-RISK)
* Produces real HSPICE .mt0 with delay_rise_ns/delay_fall_ns across 6 sweep points.
* .75 hfhds201 HSPICE V-2023.12-SP1-SP1-1 e2e GREEN (job concluded, 6 numeric measures).
.option post=2 probe
vin in 0 pulse(0 1 2n 100p 100p 4n 10n)
r1 in out rv
c1 out 0 1p
.param rv=1k
.measure tran delay_rise_ns trig v(in) val=0.5 rise=1 targ v(out) val=0.5 rise=1
.measure tran delay_fall_ns trig v(in) val=0.5 fall=1 targ v(out) val=0.5 fall=1
.tran 1p 10n SWEEP rv 500 3000 500
.end
