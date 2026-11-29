package Parallel::ForkManager;
sub new { bless {}, shift }
sub start { 1 }
sub finish { }
sub wait_all_children { }
sub wait_one_child { }
sub reap_finished_children { }
1;
