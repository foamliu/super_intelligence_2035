
#!/usr/bin/perl

#use Getopt::Std;
use Getopt::Long qw(:config no_ignore_case bundling);
use feature "switch";
use lib "/proj/shdc/cad/script/package";
use Parallel::ForkManager;
use Data::Dumper;

# -v1.1,E1   2026-04-14  Empyrean ljk
# fix bug: emy2netlist only export schematic view's netlist.
# -v1.1,E2   2026-05-22  ruifan
# support read spffile

GetOptions (
  'proj|p=s' => \$proj,
  'arch|a=s' => \$arch,
  'createtb|c=s' => \$tbextname,
  'byte|b=s' => \$byteusr,
  'simulation|s' => \$simulation,
  'regnamea|r=s' => \$regusr,
  'regnameb=s' => \$regbusr,
  'logname|l=s' => \$logusr,
  'define|d=s' => \$defusr,
  'ncconfig=s' => \$ncconfusr,
  'gseed|g=s' => \$gsusr,
  'netlist|n' => \$nusr,
  'merge|m' => \$musr,
  'update|u' => \$updateusr,
  'U' => \$updateusrforce,
  'verilog|v' => \$verilog,
  'sdf=s' => \$sdfusr,
#  'spf' => \$spfusr,
  'local' => \$usrlocal,
  'queue|q=s' => \$queue_name,
  'noprobe' => \$noprobeusr,
  'rannum=s' => \$rannumusr,
  'debug' => \$debugusr,
  'tool=s' => \$simulator,   
  'msiebuild' => \$msiebuildusr,
  'msierun' => \$msierunusr,
  'vps' => \$vpsusr,
  'cov' => \$covusr,
#  'report=s' => \$reportusr,
  'plus|o=s' => \$plususr,
  'freq|f=s' => \$frequsr,   
  'help|h' => \$help
);
$current_dir = `pwd`;
$user_mes = `whoami`;
chop $user_mes;
$date_mes = `date`;
chop $current_dir; 
$work_dir=$current_dir;


$bsub_cmd= `which bsub`;
chop $bsub_cmd;
my @definelist="";
my $regdeffile="";
my %spfinfo;

my $xrunver = "23.09.003_os7";
if ($simulator eq "xrun") 
{
 $simulator = "xrun";
 $simlib = "xcelium.d";
}
elsif ($simulator eq "ncverilog") 
{
 $simulator = "ncverilog";
 $simlib = "INCA_libs";
}
else
{
 $simulator = "irun";
 $simlib = "INCA_libs";
}


if($help) {
    print "\n";
    print "-p <proj_name/db_version>    (i.e. DBRMA/V0 )\n";
    print "-a <arch_name>               (i.e. lpddr4, default lpddr4)\n";
    print "-c <vtb ext name>            (create verilog tb rundir)\n";
    print "-n                           (extract fullchip netlist)\n";
    print "-u                           (add new link files)\n";
    print "-U                           (force update some TB files)\n";
    print "-b <byte mode>               (i.e. vsim -s -b \"x8 hibyte\")\n";
    print "-s                           (run verilog simulation)\n";
    print "-v                           (for verilog team to setup their own SOS workarea)\n";
    print "-r <regression name>         (in Regressions/*.run)\n";
    print "-l <log name>                (default log)\n";
    print "-d <define list>             (i.e. vsim -s -d \"ANALOGVEC DUALCHANNEL\" )\n";
    print "-g <global random seed>      (default random seed range 0~2**31 )\n";
    print "-q <queue name>              (set queue name, i.e. verilog)\n";
    print "--ncconfig <ncoption>        (i.e. vsim -s --ncconfig \"+ncnowarn+XXX\" )\n";
    print "--regnameb <regression name> (for channel B)\n";
    print "--sdf <corner>               (extract sdf, work with -n for CVPS)\n";
#    print "--spf                        (extract spf, work with -n for CVPS post-layout)\n";
    print "--noprobe                    (will not dump waveform)\n";
    print "--rannum <random num>        (new random log)\n";
    print "--local                      (worklib is in your local run dir)\n";
#    print "--report <log_dir>           (report simulation status in log dir, \"all\", means all log_dir)\n";
    print "-h                           (help)\n";   
}
if($arch) { $tbarch = $arch; } 
else { 
    my $tbconfigfile = $work_dir."/config/tbconfig";
    if(-e $tbconfigfile) {
        my @tmp_mes=split(/\s+/,`grep tbarchetecture $tbconfigfile`);
        if($tmp_mes[2]) { $tbarch = $tmp_mes[2]; }
        else { 
            $tbarch = "lpddr4";
            print "Didn't define archtecture in tbconfig, use default lpddr4";
        }
    }
    else { 
        $tbarch = "lpddr4"; 
        print "Didn't define archtecture, use default lpddr4";
    } 
}

if($proj) 
{ 
    my @db_mes=split(/\//,$proj);
    $tbproj = $db_mes[0]; 
    if($db_mes[1]) 
    {   
        $db_version=$db_mes[1];
    } else {
        given($tbproj) {
            when ("mq06a1") {print "Didn't define dbversion, use default V0"; $db_version = "V0";}
            when ("mq08a1") {print "Didn't define dbversion, use default TV"; $db_version = "TV";}
            default {print "Didn't define dbversion, use default V0"; $db_version = "V0";}
        }
    }
} 
else { 
    my $tbconfigfile = $work_dir."/config/tbconfig";
    if(-e $tbconfigfile) {
        my @tmp_mes=split(/\s+/,`grep tbprojectname $tbconfigfile`);
        if($tmp_mes[2]) 
        {  
            $tbproj = $tmp_mes[2]; 
        } else { 
            print "Didn't define project name in config/tbconfig; use default DBRMA\n";
            $tbproj = "DBRMA";
        }
        @tmp_mes=split(/\s+/,`grep dbversion $tbconfigfile`);
        if($tmp_mes[2]) 
        {  
            $db_version = $tmp_mes[2]; 
        } else { 
            given($tbproj) {
                when ("mq06a1") {print "Didn't define dbversion, use default V0"; $db_version = "V0";}
                when ("mq08a1") {print "Didn't define dbversion, use default TV"; $db_version = "TV";}
                default {print "Didn't define dbversion, use default V0"; $db_version = "V0";}
            }    
        }
    }
    else { 
        print "Didn't define project name and version in config/tbconfig; use default DBRMA/V0\n";
        $tbproj = "DBRMA"; 
        $db_version = "V0";
    }
}
$cdslibfile = "cds.lib_".$db_version;


$tborgdir = "/proj/$tbproj/$db_version/sim/verilog/$tbarch"."_tb";
$projdir = "/proj/$tbproj/$db_version/sim/verilog/$tbproj";

#$projdir = "/proj/ddjna/$db_version/sim/verilog/$tbproj";
#$projdir = "/proj/ddjna/V0_20250705/sim/verilog/ddjoc";
##if(-e $tborgdir) {}
##else {   
### FIX-ME : 
##    $tborgdir = "/proj/$tbproj/V0/sim/verilog/$tbarch"."_tb"; 
##    #$tborgdir = "/proj/ddjna/V0_20250705/sim/verilog/$tbarch"."_tb"; 
##}
#$tborgdir .= "_tb";
#$tborgdir = "/proj/mq06a1/V0/sim/verilog/lpddr4_tb";
#$tborgdir = "/proj/ddjna/V0_20250705/sim/verilog/lpddr5"."_tb"; 

if($tbarch eq "lpddr4")
{
    @lnfile = (
    "lpddr4_interface.sv",
    "lpddr4_package.svp",
    "lpddr4_specdef.sv",
    "lpddr4_tasks.svp",
    "lpddr4_test.svp",
    "timing_load.svp",
    "timing_table",
    "compare_tasks.sv",
    "top.sv",
    "pevave_tasks.sv",
    "libs",
    "proj_special.sv",
    "proj_monitors.sv",
    "lpddr4_idd_tasks.sv",
    "lpddr4_model.v",
    "lpddr4_model_parameter.v"
    );
    @patterns = (
    "patterns",
    "Regressions"
    );
    @cpfile = (
    "A_Pattern_Sim.v",
    "B_Pattern_Sim.v",
    "Pattern_tasks.v"
    );
    @cpbin = (
    "bin"
    );
    @confile = (
    "probe.tcl"
    );
    @configfile = (
    ".simrc",
    ".simrc_merge",
    ".vlogifrc",
    "si.env",
    "cds.lib",
    "tbconfig"
    );
} 
if($tbarch eq "lpddr5")
{
    @lnfile = (
    "lpddr5_interface.sv",
    "lpddr5_package.sv",
    "lpddr5_specdef.sv",
    "lpddr5_tasks.sv",
    "lpddr5_test.sv",
    "timing_load.sv",
    "timing_table",
    "timing_table_ff",
    "timing_table_ss",
    "compare_tasks.sv",
    "top.sv",
    "pevave_tasks.sv",
    "libs",
    #"libsdb",
    "proj_special.sv",
    "lpddr5_idd_tasks.sv",
    "lpddr5_model.v",
    "lpddr5_model_parameter.v"
    );
    @lnprojfile = (
    "timing_load.sv",
    "timing_table",
    "timing_table_ff",
    "timing_table_ss",
    "compare_tasks.sv",
    "top.sv",
    "pevave_tasks.sv",
    "libs",
    "libsdb",
    "proj_special.sv",
    "proj_monitors.sv" 
    );
    @patterns = (
    "patterns",
    "Regressions",
    "proj_monitor",
    "coverage" 
    );
    @sdffile = (
    #"sdf"
    );
    @cpfile = (
    "A_Pattern_Sim.v",
#    "B_Pattern_Sim.v",
    "Pattern_tasks.v"
    );
    @cpbin = (
    "bin"
    );
    @confile = (
    "probe.tcl"
    );
    #@configfile = (
    #".simrc",
    #".simrc_merge",
    #".simrc_sdf",
    #".vlogifrc",
    #"si.env",

    #"si_sdf.env",
    #"sdf.tcl",
    #"cds.lib",
    #"tbconfig"
    #);
    # for Aether
    @configfile = ("verilog.rc", "verilog.rc_merge", "verilog.rc_sdf", "emy.env",
                  "form.rc", "form_sdf.rc", "sdf.tcl", "lib.defs", "tbconfig", "cds.lib");
} 
if($tbarch eq "ddr5")
{
    @lnfile = (
    "ddr5_interface.sv",
    "ddr5_package.sv",
    "ddr5_specdef.sv",
    "ddr5_tasks.sv",
    "ddr5_test.sv",
    "timing_load.sv",
    "timing_table",
    "ddr5_genvector.sv",
    "compare_tasks.sv",
    "top.sv",
    "ddr5_timing.sv",
    "ddr5_pevave.sv",
    "libs",
    "libsdb",
    "proj_special.sv",
    "proj_package.sv",
    #"proj_monitors.sv",
    #"ddr5_idd_tasks.sv",
    "ddr5_in_house.sv"
    );
    @patterns = (
    "patterns",
    "Regressions",
    "proj_monitor"
    );
    @cpfile = (
    "A_Pattern_Sim.v",
#    "B_Pattern_Sim.v",
    "Pattern_tasks.v",
    "tb_defines.v"
    );
    @cpbin = (
    "bin"
    );
    @confile = (
    "probe.tcl"
    );
    @configfile = (
    ".simrc",
    ".simrc_merge",
    ".simrc_sdf",
    ".vlogifrc",
    "si.env",
    "si_sdf.env",
    "sdf.tcl",
    "cds.lib",
    "tbconfig"
    );
} 

$topblockname = $tbproj."TOP";
$topblocklib = $tbproj."_top";
$verificationmode = "FullChip";
$netlistversion = "netlistversion = ";
$blocktopsimfile = "BLOCKTOP.v";
$blockhierachy = "";

if($tbextname)
{  
    # for verilog team to setup their own workarea
    if ($verilog) {
        $verilog_sos = "/proj/$tbproj/$db_version/workdir/$user_mes/sos_manage_$tbarch";
        system("echo verilog_sos path : $verilog_sos");
        # check if his/her own workarea exist
        if (-e $verilog_sos) {
        #    # exist
            system("echo SOS path $verilog_sos exist!");
        } else {
            system("echo SOS path $verilog_sos doesnot exist!");
            system("mkdir $verilog_sos;");
            system("cd $verilog_sos; soscmd newworkarea DDV_SOS LPDDR5 $verilog_sos -L CACHED;");
            system("cd $verilog_sos; soscmd populate $tbarch"."_tb $tbarch/$tbproj");
        }
    }
    
    if ($verilog) {
        # return back to origin path
        $tborgdir = "$verilog_sos/$tbarch"."_tb";
        $projdir  = "$verilog_sos/$tbarch/$tbproj";
    }
    $work_dir="verilog.".$tbarch.".".$tbproj.".".$tbextname;
    if(-e $work_dir)
    {
        my @time_mes=split(/\s+/,$date_mes);
        $work_dir = $work_dir.".".$time_mes[1].$time_mes[2];
        @time_mes=split(/:/,$time_mes[3]);
        $work_dir = $work_dir.".".$date_mes[1].$date_mes[2].$time_mes[0].$time_mes[1].$time_mes[2];
    }
    system("mkdir $work_dir");
    my $worktb = $current_dir."/".$work_dir;
    #&gentblnfile($tborgdir,$worktb);
    &gentblnfile($tborgdir,$worktb,"link");
    &genprojlnfile($projdir,$worktb,"link");
    #&genpatternsfile($tborgdir,$worktb);
    &genpatternsfile($tborgdir,$projdir,$worktb);
    &gentbprobefile($projdir,$worktb,"copy");
    &gentbcpfile($tborgdir,$worktb);
    &gentbcpbin($tborgdir,$worktb);
    &gentbcpsdf($tborgdir,$worktb);
    &gentoppatternfile($projdir,$worktb);
    &gentbconfigfile($projdir,$worktb,"copy");
    $work_dir = $worktb;
    if(-e "$worktb/netlist")
    {} else {  system("mkdir $worktb/netlist"); }
}

if($updateusr || $updateusrforce)
{
    #&gentblnfile($tborgdir,$work_dir);
    &gentblnfile($tborgdir,$work_dir,"link");
    &genprojlnfile($projdir,$work_dir,"link");
    &genpatternsfile($tborgdir,$projdir,$work_dir);
    &gentbcpbin($tborgdir,$work_dir);
    &gentbcpsdf($tborgdir,$work_dir);
    &gentbprobefile($tborgdir,$work_dir,"local");
    if(-e "$work_dir/netlist") {} 
    else {  system("mkdir $work_dir/netlist"); }
    if($updateusrforce) {
       &gentbconfigfile($tborgdir,$work_dir,"copy");
    } else {
       &gentbconfigfile($tborgdir,$work_dir,"update");
    }
}

if($nusr)
{ 
    
    chdir $work_dir;
    my $netlistrundir = $work_dir."/netlist";
    if(-e $netlistrundir) {} 
    else {  system("mkdir netlist"); }
    &gentbconfigfile($tborgdir,$work_dir,"netlist");
    chdir $netlistrundir;
    my @time_mes=split(/\s+/,$date_mes);
    my $netlistfolder = $db_version."_".$topblockname."_".$time_mes[5].$time_mes[1].$time_mes[2];
    print("topblockname is $topblockname\n");
    @time_mes=split(/:/,$time_mes[3]);
    $netlistfolder = $netlistfolder.".".$date_mes[1].$date_mes[2].$time_mes[0].$time_mes[1].$time_mes[2];
    system("mkdir $netlistfolder");
    $netlistrundir = $netlistrundir."/".$netlistfolder;
    $netlistversion = $netlistversion.$netlistfolder;
    chdir $netlistrundir;
    print("netlist: $netlistrundir ... \nwork: $work_dir\n");

    system("rm -Rf tbconfig_tmp");
    system("grep -v netlistversion $work_dir/config/tbconfig > tbconfig_tmp");
    system("echo $netlistversion >> tbconfig_tmp");
    if($sdfusr)
    {   
        $sdffilename = "chipsdffile = ".$topblockname.".sdf.gz";
        system("grep -v chipsdffile tbconfig_tmp > tbconfig_tmp1");
        system("rm -Rf tbconfig_tmp");
        system("mv tbconfig_tmp1 tbconfig_tmp");
        system("echo $sdffilename >> tbconfig_tmp"); 
        $sdffilename = $topblockname.".sdf.gz";

        ## lei add for sdf switch flow
        #&getdvfsmode("tbconfig_tmp");
        ## leo.zhao @2024/07/30: support spffile in tbconfig
        $spffile = `grep '^\\s*spffile\\s*=' tbconfig_tmp`;
        chomp($spffile);
        $spffile =~ s/^\s*spffile\s*=\s*//;
        $spffile =~ s/\s*$//;
        if($spffile =~ /^(\S+)$/) { ## case1: fullchip spf, no hierpath need
          $spfinfo{$1} = "fullchip";
        }elsif($spffile =~ /^\S+\s+\S+/) { ## case2: block spf, with hierpath, eg: "A.spf I_A B.spf I_B1 I_B2"
          my @tmpspf = split /\s+/, $spffile;
          my $spf;
          while(my $arg = shift(@tmpspf)) {
            if($arg !~ /^I/ && $arg =~ /spf/) {
              $spf = $arg;
            }else{
              if(not defined $spfinfo{$spf}) {
                $spfinfo{$spf} = $arg;
              }else{
                $spfinfo{$spf} .= " $arg";
              }
            }
          }
        }
    }
    

    system("rm -Rf $work_dir/config/tbconfig");
    system("mv tbconfig_tmp $work_dir/config/tbconfig");
    # for merge
    if($musr) {  
        # for nc-verilog
        #system("cp $work_dir/config/.simrc_merge .simrc"); 
        ## for Aether
        system("cp $work_dir/config/verilog.rc_merge verilog.rc"); 
    } else    {  
        system("cp $work_dir/config/verilog.rc ."); 
    }
    system("cp $work_dir/config/form.rc .");
    system("cp $work_dir/config/emy.env .");
    if(-e "$work_dir/config/lib.defs_tmp")
    {   system("mv $work_dir/config/lib.defs_tmp lib.defs"); }
    else {
        print "Please double check your tbconfig and cds.lib\n";
        system("cp $work_dir/config/lib.defs .");
    }

    if($sdfusr)
    {    
        my $sdfdefline = "set blockname ";
        $sdfdefline = $sdfdefline.$topblockname;
        my $ptrundir = "pt_dir";
        if(not -e $ptrundir)
        {
            system("mkdir $ptrundir");
        }
        system("echo $sdfdefline'\n' > sdf_tmp.tcl");
        system("cat $work_dir/config/sdf.tcl >> sdf_tmp.tcl");
        if($verificationmode eq "BLOCK")
        {   if($blockhierachy ne "")
            {
             &genptsdftcl("sdf_tmp.tcl",$blockhierachy);
            }
        }
        system("mv sdf_tmp.tcl $ptrundir/sdf.tcl");
        system("rm -Rf $ptrundir/libsdb");
        system("ln -s $work_dir/libs/charlibs/$sdfusr $ptrundir/libsdb");
        # 2024-08-08
        #system("cp $work_dir/config/.vlogifrc $ptrundir/.");
        #system("cp $work_dir/config/.simrc_sdf $ptrundir/.simrc");
        #simrc_modification("$ptrundir/.simrc");
        #system("cp $work_dir/config/form.rc $ptrundir/");
        #wanglei
        system("cp $work_dir/config/form_sdf.rc $ptrundir/form.rc");
        system("cp $work_dir/config/verilog.rc_sdf $ptrundir/verilog.rc");
        simrc_modification("$ptrundir/verilog.rc");

        if(scalar keys %spfinfo > 0) {  ## only merge 0dlygate cell in post layout SDF generation, so spf must exist
          #simrc_add0dlygatecells("$ptrundir/.simrc");
          simrc_add0dlygatecells("$ptrundir/verilog.rc");
          post_layout_sdf_modify("$ptrundir/sdf.tcl");
        }
        #system("grep -E \"simLibName|simCellName\" si.env > $ptrundir/si.env");
        if(not -e "emy.env") { system("cp -a $work_dir/config/emy.env ./"); }
        if(not -e "lib.defs") { system("cp -a $work_dir/config/lib.defs ./"); }
        system("grep -E \"simLibName|simCellName\" emy.env > $ptrundir/emy.env");
        #system("grep -vE \"simLibName|simCellName\" $work_dir/config/si_sdf.env >> $ptrundir/si.env");
        system("grep -vE \"simLibName|simCellName\" $work_dir/config/emy_sdf.env >> $ptrundir/emy.env");
        #system("cp cds.lib $ptrundir/.");
        system("cp lib.defs $ptrundir/");
        $ptrundir = $netlistrundir."/"."$ptrundir";
        
        my $netlistjobtype = 'ptnrun,normalnrun';
        my @njobarr = split( /,/, $netlistjobtype );
        my $pm = new Parallel::ForkManager($#njobarr+1);
        foreach $jobn(@njobarr)
        {
            $pm->start and next;
            # 2024-08-08
            my $runLibNameLine = `awk '/simLibName/' emy.env`;
            chop $runLibNameLine;
            @runLibStrArray    = split(/[= \t]+/, $runLibNameLine);
            my $runLibName     = $runLibStrArray[1];
            my $topCellNameLine = `awk '/simCellName/' emy.env`;
            chop $topCellNameLine;
            @runCellStrArray    = split(/[= \t]+/, $topCellNameLine);
            my $topCellName     = $runCellStrArray[1];
            my $topViewName = `awk -F= '/simViewName/{gsub(/[ \t"]/, "", \$2); print \$2}' emy.env`;
            chop $topViewName;

            if($jobn eq "ptnrun")
            {
                chdir $ptrundir;
                # 2024-08-08
                #system("si -batch -command netlist -cdslib ./cds.lib > si.log &");
                #print "emy2netlist $runLibName $topCellName schematic -t verilog -o netlist -libdef lib.defs";
                system("emy2netlist \"$runLibName\" \"$topCellName\" \"$topViewName\" -t verilog -o netlist -libdef lib.defs > emy.log &");

                #&netlistwaitprogress($ptrundir,"si.log","PTNetlist"); 
                &netlistwaitprogress($ptrundir,"emy.log","PTNetlist");
                print "Start to generate SDF, Please wait!\n";
                &wait_netlist_complete("netlist");#jack
                if(-s "netlist")
                {
                    &genptverilognetlist;
                    my $sdfcmd = "pt_shell -f sdf.tcl > pt.log";
                    if($queue_name)
                    {   system("$bsub_cmd -I -J PTJOB -q $queue_name $sdfcmd"); }
                    else
                    {   system("$sdfcmd"); }
                    if(-e "$ptrundir/$sdffilename")
                    {   print "$ptrundir/$sdffilename is generated!!\n"; }
                    else
                    {   print "Please Check $ptrundir/pt.log PT Error!!\n"; }
                } else {
                    print "PT netlist Failed!\n";
                }
 
            } else {
                chdir $netlistrundir;
                #print "emy2netlist $runLibName $topCellName schematic -t verilog -o netlist -libdef lib.defs";
                system("emy2netlist \"$runLibName\" \"$topCellName\" \"$topViewName\" -t verilog -o netlist -libdef lib.defs > emy.log &");
                #system("si -batch -command netlist -cdslib ./cds.lib > si.log &");
                #&netlistwaitprogress($netlistrundir,"si.log","SIMNetlist"); 
                &netlistwaitprogress($netlistrundir,"emy.log","SIMNetlist");
            }
            $pm->finish;
         }   
         $pm->wait_all_children;
         chdir $netlistrundir;
    } else {
         # 2024-08-08
         if(not -e "emy.env") { system("cp -a $work_dir/config/emy.env ./"); }
         if(not -e "lib.defs") { system("cp -a $work_dir/config/lib.defs ./"); }
         my $runLibNameLine = `awk '/simLibName/' emy.env`;
         chop $runLibNameLine;
         @runLibStrArray    = split(/[= \t]+/, $runLibNameLine);
         my $runLibName     = $runLibStrArray[1];
         my $topCellNameLine = `awk '/simCellName/' emy.env`;
         chop $topCellNameLine;
         @runCellStrArray    = split(/[= \t]+/, $topCellNameLine);
         my $topCellName     = $runCellStrArray[1];
         my $topViewName = `awk -F= '/simViewName/{gsub(/[ \t"]/, "", \$2); print \$2}' emy.env`;
         chop $topViewName;
         # print "emy2netlist $runLibName $topCellName $topViewName -t verilog -o netlist -libdef lib.defs\n";
         system("emy2netlist \"$runLibName\" \"$topCellName\" \"$topViewName\" -t verilog -o netlist -libdef lib.defs > emy.log");
         &netlistwaitprogress($netlistrundir,"emy.log","SIMNetlist");
         #system("si -batch -command netlist -cdslib ./cds.lib > si.log &");
         #&netlistwaitprogress($netlistrundir,"si.log","SIMNetlist"); 
    }
    #&netlistrunfile;
    #system("./netlistrun");
    print "Please see the netlist log file for more detail\n";
    print "$netlistrundir/emy.log\n";
    
    my $netlisterror = `grep ERROR emy.log`;
    if($netlisterror) {
        system("grep ERROR emy.log");
    } else {
        # post process netlist for tsv requested by Biao Chen on 2024/05/31
        if($tsvusr) {
            print "Post process netlist for tsv...";
            postProcessNetlistForTSV("$netlistrundir/netlist");
        }
        if ($verificationmode eq "BLOCK") {
            my $controlflag = "none";
            my $blocktopfile = $blocktopsimfile;
            my $blocktbline = "";
            open(BLOCKTOPFILE, ">$blocktopfile");
            #print BLOCKTOPFILE ("`define CDELAYWEIGHT 0.5\n\n");
            print BLOCKTOPFILE ("`timescale 1ps / 1ps\n\n");
            print BLOCKTOPFILE ("`include \"netlist\"\n\n");
            print BLOCKTOPFILE ("module TOP ();\n\n");
            print BLOCKTOPFILE ("// Please start your pattern here\n\n");
            print BLOCKTOPFILE ("initial\n");
            print BLOCKTOPFILE ("begin\n\n");
            print BLOCKTOPFILE ("end\n\n");
 
            open(NETLISTFILE, "netlist") or die "can not open netlist $!";
            while(<NETLISTFILE>)
            {
                chop $_;
                if((/^module\s+$topblockname\s+/) || (/^module\s+$topblockname\(/))
                {
                    $controlflag = "start";
                }
                if($controlflag eq "start")
                {
                    $blocktbline = $_;
                    if(/^module/) {
                        $blocktbline =~ s/module//g;
                        $blocktbline =~ s/$topblockname/$topblockname Chip /g;
                    }
                    $blocktbline =~ s/\(\s+/\(/g;
                    $blocktbline =~ s/\(/\(\./g;
                    $blocktbline =~ s/\s+\)/\)/g;
                    $blocktbline =~ s/\)/\(\)\)/g;
                    $blocktbline =~ s/\s+\,//g;
                    $blocktbline =~ s/\,\s+/\,/g;
                    $blocktbline =~ s/\,/\(\)\,\n\./g;
                    print BLOCKTOPFILE ("$blocktbline\n");
                    if(/$\;/) {
                        $controlflag = "end";
                    }
 
                }
            }
            close(NETLISTFILE);

            print BLOCKTOPFILE ("\n\nendmodule\n\n");
            close(BLOCKTOPFILE);
            system("chmod 775 $blocktopfile");
            rename($blocktopfile,"BLOCKTOPTEST_tmpdelete.v");

            open(BLOCKTOPFILE, ">$blocktopfile");
            open(NETLISTFILE, "BLOCKTOPTEST_tmpdelete.v") or die "can not open BLOCKTOPTEST_tmpdelete.v $!";
            while(<NETLISTFILE>)
            {
                $blocktbline = $_;
                if((/\.\s+/)||(/\.\n/))
                {
                    $blocktbline = "";
                    $controlflag = "find";
                }
                if((/^\s+\w/) &&($controlflag eq "find"))
                {
                    chop $blocktbline;
                    $blocktbline =~ s/\s+/\./g;
                    $blocktbline = $blocktbline."\n";
                    $controlflag = "end";
                }
                #print "lee:$blocktbline";
                print BLOCKTOPFILE ("$blocktbline");
            }
            close(NETLISTFILE);
            close(BLOCKTOPFILE);
            my $blocktoptbfile = "BLOCKTOPTEST_tmpdelete.v";
            system("rm -Rf $blocktoptbfile");
 
            $blocktoptbfile = $blocktopfile;
            if(-e "$work_dir/$blocktopfile") {
                $blocktoptbfile = "BLOCKTOP_NEW.v";
            }
            system("rm -Rf $work_dir/$blocktoptbfile");
            system("cp $blocktopfile $work_dir/$blocktoptbfile");
        }
        
    }
    chdir $work_dir;
    if($sdfusr)
    {
#        if(-e "./netlist/$netlistfolder/pt_dir/$sdffilename")
#        {   system("rm -Rf $sdffilename"); 
#            system("ln -s ./netlist/$netlistfolder/pt_dir/$sdffilename ./. ");
#        }
         if(-e "./netlist/$netlistfolder/pt_dir/$sdffilename")
         {   #system("rm -Rf $sdffilename");
             $sdf_folder = "sdf";
             $sdf_dir = "$work_dir/$sdf_folder";
             chdir $sdf_dir;
             system("ln -snf ./netlist/$netlistfolder/pt_dir/$sdffilename ");
             system("ncsdfc $sdffilename ");
         }        
    }
}

# simulation
if($logusr) {  $logname = $logusr; } else {  $logname = "log";} 
if($defusr) {  $defusr =~ s/^\s+|\s+$//g; @deflist=split(/\s+/,$defusr); }
if($plususr) {  @pluslist=split(/\+/,$plususr); }
if($ncconfusr) {  @conflist=split(/\s+/,$ncconfusr); }
if($regusr) {  $regname = $regusr; } else {  $regname = "noregression";} 
if($regbusr){  $regnameb= $regbusr;} else {  $regnameb= "";} 
if($byteusr)
{  
    @bmlist = split(/\s+/,$byteusr);
    $bytemode = "";
    foreach $bmname (@bmlist)
    {
        if($bytemode) {  $bytemode = $bytemode."_".$bmname; }
        else { $bytemode = $bytemode.$bmname;}
    }
} else {  
    if($tbarch eq "ddr5")
    {
    @bmlist = "x8";
    $bytemode= "x8";
    }
    else
    {  
    @bmlist = "x16";
    $bytemode= "x16";
    }
}

if ($frequsr) {$plusmode=".".$bytemode."_".$frequsr;}
else {$plusmode=".".$bytemode;}

if($plususr)
{   shift(@pluslist);
    foreach $plusname (@pluslist)
    {
        $plusmode = "_".$plusname.$plusmode;
    }
}

if($gsusr)  {  $gseed = $gsusr;}     else {  $gseed = int(rand(2**31)); }

$workregname = $regname;
if($regusr eq "random") 
{   if($rannumusr ne "") 
    { $workregname = $regname.$rannumusr; }
    else { $workregname = $regname; }
}     
else {  $workregname = $regname;} 

$nochipconfig = "no";
$deincworklib = "no";
$usesdf = "no";
#$jobstatusfile = "jobstatus.log";
if($defusr) {
   foreach $sigdef (@deflist)
   { if($sigdef eq "USESDFX") 
     {   $usesdf = "yes"; }
   }
}

if($simulation)
{
    #srand(time());
    chdir $work_dir;
    my $worktb = $work_dir;

    my $tbtopcell= `grep tbprojecttopname $worktb/config/tbconfig`;
    #print "lee:$tbtopcell\n";
    my @usrtopcell=split(/\s+/,$tbtopcell);
    #print "lee:@usrtopcell\n";
    if($usrtopcell[2]) {$duttopcell=$usrtopcell[2];}
    else {$duttopcell = $tbproj."F"; }

    if(-e $logname) {} else { mkdir $logname; }
    $worktb = $work_dir."/".$logname;
#    my $runtime = `date`;
#    my @time_mes=split(/\s+/,$runtime);
#    $worktb = $worktb."/".$time_mes[1].$time_mes[2];
#    @time_mes=split(/:/,$time_mes[3]);
#    $worktb = $worktb."_".$date_mes[1].$date_mes[2].$time_mes[0].$time_mes[1].$time_mes[2];

    $regdeffile = "./Regressions/".$regname.".def";  
    if (-e $regdeffile)
    {
       open(DEFINE, "<$regdeffile") or die "Cannot open $regdeffile";
       @linelist=<DEFINE>;
       my $max_pm = $#linelist+1;
       my $pm = new Parallel::ForkManager($max_pm);
       foreach $line(@linelist)
       {   
          $pm->start and next;
          if ($line =~ /\+/)
          {  
             chomp($line);
             my $listname;
             my $worktb_tmp=$worktb;
             $listname= $plusmode;
             $line =~ s/define//g;
             @definelist = split(/\s*\++\s*/,$line);
             shift(@definelist);
             foreach $defname (@definelist)
             {   
                #$defname =~ s/\s//g;
                $listname = "_".$defname.$listname;
             }
             if($regbusr)
             {   $worktb_tmp = $worktb_tmp."/".$workregname.".".$regnameb.$listname; }
             else {  $worktb_tmp = $worktb_tmp."/".$workregname.$listname; }
             &runsim($work_dir,$worktb_tmp,$listname);
          } 
          $pm->finish;
       } 
       $pm->wait_all_children;
    }
    else
    {
        if($regbusr)
        {   $worktb = $worktb."/".$workregname.".".$regnameb.$plusmode; }
        else {  $worktb = $worktb."/".$workregname.$plusmode; }
        &runsim($work_dir,$worktb,$plusmode);
    }
}
chdir $work_dir;

sub runsim {
    my($work_dir,$worktb,$listname) = @_;
    $listname =~ s/\=//g;
    if(-e $worktb) {} else { mkdir $worktb; }
    #&gentblnfile($work_dir,$worktb);
    &gentblnfile($work_dir,$worktb,"copy");
    &genprojlnfile($work_dir,$worktb,"copy");
    &gentbconfigfile($work_dir,$worktb,"copy");
    #&genpatternsfile($work_dir,$projdir,$worktb);
    # here we should use worktb instead of projdir to link patterns
    # so that regression will be done with local patterns
    &genpatternsfile($work_dir,$worktb,$worktb);
    &gensdffile($work_dir,$worktb);
    if($regusr) {} 
    else {  
        &gentbcpfile($work_dir,$worktb); 
        &gentbprobefile($work_dir,$worktb,"copy"); 
    }
    chdir $worktb;
    ############ for msie ################    
    my $allsimfile = $worktb;
    #my $snapshotfile = $work_dir."/".$logname."/".$msierunusr."/"."xcelium.d";
    #my $partitionfile = $work_dir."/".$logname."/".$msierunusr."/"."xcelium.d/run.d/partition.txt"; 
    my $snapshotfile = $work_dir."/".$logname."/"."noregression.x16"."/"."xcelium.d";
    my $partitionfile = $work_dir."/".$logname."/"."noregression.x16"."/"."xcelium.d/run.d/partition.txt"; 
    ######################################    
    if($msiebuildusr)
    {  
       system("rm -Rf A_Pattern_Sim.v"); 
       system("touch A_Pattern_Sim.v"); 
    }
    if($regusr)
    {
        my $regrunfile_func = "./Regressions/function/".$regname.".run";
        my $regrunfile_dft  = "./Regressions/proj_function/".$regname.".run";
        my $regincfile_func = "./Regressions/function/".$regname.".inc";
        my $regincfile_dft  = "./Regressions/proj_function/".$regname.".inc";
        if (-e $regrunfile_func) {
            $regrunfile = $regrunfile_func; 
        } elsif (-e $regrunfile_dft) {
            $regrunfile = $regrunfile_dft; 
        } else {
            $regrunfile = "./Regressions/".$regname.".run"; 
        }
        if (-e $regincfile_func) {
            $regincfile = $regincfile_func; 
        } elsif (-e $regincfile_dft) {
            $regincfile = $regincfile_dft; 
        } else {
            $regincfile = "./Regressions/".$regname.".inc"; 
        }

        if($noprobeusr)
        {  &gentbprobefile($work_dir,$worktb,"noprobe"); }
        else
        {  &gentbprobefile($work_dir,$worktb,"local"); }
        if(-e $regrunfile)
        {  
           system("rm -Rf A_Pattern_Sim.v"); 
           system("cp $regrunfile A_Pattern_Sim.v"); 
        }
        if(-e $regincfile)
        {  
           system("rm -Rf Pattern_tasks.v"); 
           system("cp $regincfile Pattern_tasks.v"); 
        } else {
           system("rm -Rf Pattern_tasks.v");
           system("echo > Pattern_tasks.v"); 
        }

        if($regbusr)
        {
            my $regrunfile_func = "./Regressions/function/".$regname.".run";
            my $regrunfile_dft  = "./Regressions/proj_function/".$regname.".run";
            my $regincfile_func = "./Regressions/function/".$regname.".inc";
            my $regincfile_dft  = "./Regressions/proj_function/".$regname.".inc";

            if (-e $regrunfile_func) {
                $regrunfile = $regrunfile_func; 
            } elsif (-e $regrunfile_dft) {
                $regrunfile = $regrunfile_dft; 
            } else {
                $regrunfile = "./Regressions/".$regname.".run"; 
            }
            if (-e $regincfile_func) {
                $regincfile = $regincfile_func; 
            } elsif (-e $regincfile_dft) {
                $regincfile = $regincfile_dft; 
            } else {
                $regincfile = "./Regressions/".$regname.".inc"; 
            }
           if(-e $regrunfile)
           {  
              system("rm -Rf B_Pattern_Sim.v"); 
              system("cp $regrunfile B_Pattern_Sim.v"); 
           }
           if(-e $regincfile)
           {  
              system("rm -Rf B_Pattern_tasks.v"); 
              system("rm -Rf B_tmp_Pattern_tasks.v"); 
              system("more $regincfile > B_Pattern_tasks.v");
              $task_flag = "";
              open(TASKINCFILE, "Pattern_tasks.v") || die "cannot open Pattern_tasks.v\n";
              while($search_line=<TASKINCFILE>)
              {
                  chop $search_line;
                  if($search_line =~ /^.include/)
                  {
                      @rpt_data=split(/\s+/,$search_line);
                      $dupli_include = @rpt_data[1];
                      #print "lee: $dupli_include\n";
                      system("grep -v $dupli_include B_Pattern_tasks.v > B_tmp_Pattern_tasks.v");
                      system("rm -Rf B_Pattern_tasks.v"); 
                      system("mv B_tmp_Pattern_tasks.v B_Pattern_tasks.v"); 
                  } 
                  if($search_line =~ /^\s+task/)
                  {
#                      @rpt_data=split(/\s+/,$search_line);
#                      open(BTASKINCFILE, "B_Pattern_tasks.v") || die "cannot open B_Pattern_tasks.v\n";
#                      while($bsearch_line=<BTASKINCFILE>)
#                      {
#                          if($bsearch_line =~ /^\s+task/)
#                          {
#                              @brpt_data=split(/\s+/,$bsearch_line);
#                              if(@brpt_data[1] eq )
#                          }
#                      }
#                      close(BTASKINCFILE);
                  }   
              }
              close(TASKINCFILE);
              system("more B_Pattern_tasks.v >> Pattern_tasks.v"); 
              system("rm -Rf B_Pattern_tasks.v"); 
           } else {
           }
        }
    }
    system("rm -Rf $simulator.log"); 
    system("rm -Rf $simlib"); 
    if($verificationmode eq "BLOCK")
    {
        system("rm -Rf $blocktopsimfile");
        system("cp $work_dir/$blocktopsimfile .");
    } 
    if($queue_name)
    {
        my @time_mes=split(/\s+/,$date_mes);
        my $jobname = $time_mes[0].$time_mes[1].$time_mes[2]."-".$time_mes[3];
        if($regbusr)
#        { $jobname = $jobname."$regname.$regnameb.$bytemode"; }
        { $jobname = $jobname."$workregname.$regnameb.$listname"; }
        else
#        { $jobname = $jobname."$regname.$bytemode"; }
        { $jobname = $jobname."$workregname.$listname"; }
        @time_mes=split(/\s+/,$user_mes);
        $jobname = $time_mes[0]."_".$jobname;
        $tmprundir= "/tmp/".$jobname;
        $localrundir=`pwd`;
        chop $localrundir;
        &genrunfile("queue",$tmprundir); 
        $jobs_post = $jobname." is done.";
        #$postcmd = "/bin/cp -r $tmprundir/INCA_libs $localrundir/.";
        if($usrlocal||$msiebuildusr) {
          if ($msierunusr) {
             system("$bsub_cmd -J $jobname -q $queue_name -I \"cp -a $snapshotfile ./; cp $partitionfile ./;\" ./verilogrun");
          }
          else { 
            system("$bsub_cmd -J $jobname -q $queue_name ./verilogrun");
          }
        } else {
          ############ for msie ############       
          if ($msierunusr) {
             system("$bsub_cmd -J $jobname -q $queue_name -I \" mkdir $tmprundir; cp -a $allsimfile/* $tmprundir; cp $partitionfile $tmprundir; cp -a $snapshotfile $tmprundir; cd $tmprundir; ./verilogrun; cd ../ && mv -f $tmprundir $localrundir/. \"  "); 
             print "tmpdir1 name is $tmprundir\n";
          }
          ##################################  
          else {
            if(($noprobeusr) || ($deincworklib eq "yes"))
            {
            system("$bsub_cmd -J $jobname -q $queue_name -E \"mkdir $tmprundir\" -Ep \"rm -Rf $tmprundir \" ./verilogrun");
            } else {
            #system("$bsub_cmd -J $jobname -q $queue_name -E \"mkdir $tmprundir\" -Ep \"mv -f $tmprundir $localrundir/. \" ./verilogrun");
            system("$bsub_cmd -J $jobname -q $queue_name -E \"mkdir $tmprundir\" -Ep \"mv -f $tmprundir $localrundir/.; sleep 3; rm -Rf $tmprundir \" ./verilogrun");
            }
          }
        }
        system("$bsub_cmd -I -w \"ended\($jobname\)\" echo $jobs_post ");
        $logtimerpt = `date`;
        chop $logtimerpt;
        $logtimerpt = "Job:".$jobname." is done @".$logtimerpt;
        if(-e $jobname)
        {  
           ############ for msie ############
           if ($msierunusr)
           {  system("rm -rf *.shm");
              system("mv -f $jobname/*.shm ./.");
              system("mv $jobname/*.rpt ./.");
              system("mv $jobname/*.log ./.");
              system("mv $jobname/*.history ./.");
           }    
           ##################################           
           elsif(-e $simlib)
           {  
               system("cp -Rf $jobname/* ./.");
           } else {
                system("mv $jobname/* ./.");
           }
        }

        system("echo \"\" >> $simulator.log");
        system("echo $logtimerpt >> $simulator.log");
        system("grep *E $simulator.log");
        ##&rmlnfile;
        ##&rmpatternsfile;
#        &rmworklib;
#        system("rm -Rf $simlib");
        if ($msiebuildusr) {} 
        else 
        { &rmworklib;
          system("rm -Rf $simlib");
        }  
        if(($noprobeusr) || ($deincworklib eq "yes")) {}
        else { system("rm -Rf $jobname"); }
    }
    else
    {   
        &genrunfile("local","");    
        system("./verilogrun ");
        #$simval = fork();
        $logtimerpt = `date`;
        chop $logtimerpt;
        system("echo \"\" >> $simulator.log");
        system("echo \"Job start at @ $date_mes\" >> $simulator.log");
        system("echo \"Job ended at @ $logtimerpt\" >> $simulator.log");
        system("grep *E $simulator.log");
        #&rmlnfile;
        #&rmpatternsfile;
#        &rmworklib;
        if ($msiebuildusr) {} 
        else 
        { &rmworklib;}
    }    
    if ($vpsusr)
    {system("cat *.rpt");}    
}


 
sub gentblnfile {
    #my($tbdir,$worktb) = @_;
    my($tbdir,$worktb,$cpmode) = @_;
    foreach $sigfile (@lnfile)
    {
        my $linkfile = $tbdir."/".$sigfile;
        my $linkfiledb = $tbdir."/".$sigfile."_".$db_version;
        if(-e $linkfile)
        {  #system("rm -Rf $worktb/$sigfile");
           #if(($sigfile eq "libs")||($sigfile eq "libsdb"))
           if($sigfile eq "libs")
           {
                if (-e "$worktb/$sigfile") {}
                else { system("mkdir $worktb/$sigfile"); }
               my $linklibs = $tbdir."/".$sigfile."/".$db_version;
               if(-e $linklibs)
               {
                   if(<$linklibs/*>)
                   {   system("ln -sf $linklibs/* $worktb/$sigfile/."); }
                   else
                   {   print "$linklibs is empty\n"; }
               } else
               {
                   if(<$linkfile/*>) {
                       system("ln -sf $linkfile/* $worktb/$sigfile/.");
                   } else {
                       print "$linkfile is empty\n"; 
                   }    
               }
           } else 
           { 
               if(-e $linkfiledb)
               { 
                  system("ln -sf $linkfiledb $worktb/$sigfile");
               } else
               {  if ($cpmode eq "copy") {
                        system("cp -L $linkfile $worktb/. 2>/dev/null");
                    }
                  else
                  {system("ln -s $linkfile $worktb/. 2>/dev/null");}
               }   
           }
        }
    }
 }
sub genprojlnfile {
    my($tbdir,$worktb, $cpmode) = @_;
    foreach $sigfile (@lnprojfile)
    {
        my $linkfile = $tbdir."/".$sigfile;
        my $linkfiledb = $tbdir."/".$sigfile."_".$db_version;
        if(-e $linkfile)
        {  system("rm -Rf $worktb/$sigfile");
           #if(($sigfile eq "libs")||($sigfile eq "libsdb"))
           if($sigfile eq "libs")
           {
               system("mkdir $worktb/$sigfile");
               my $linklibs = $tbdir."/".$sigfile."/".$db_version;
               if(-e $linklibs)
               {
                   if(<$linklibs/*>)
                   {   system("ln -s $linklibs/* $worktb/$sigfile/."); }
                   else
                   {   print "$linklibs is empty\n"; }
               } else
               {
                   if(<$linkfile/*>) {
                       system("ln -s $linkfile/* $worktb/$sigfile/.");
                   } else {
                       print "$linkfile is empty\n"; 
                   }    
               }
           } else 
           { 
               if(-e $linkfiledb)
               { 
                  system("ln -s $linkfiledb $worktb/$sigfile");
               } else
               {  if ($cpmode eq "copy")
                  {system("cp -L $linkfile $worktb/.");}
                  else
                  {system("ln -s $linkfile $worktb/.");}
               }   
           }
        }
    }
 }
sub genpatternsfile {
    my($tbdir,$projdir,$worktb) = @_;
    my @functions=("function", "proj_function", "");
    my $pat_dir_func;
    foreach $sigfile (@patterns)
    {
        if (($sigfile eq "patterns") || ($sigfile eq "Regressions")) {
            for my $func (@functions) {
                if ($func eq "function") {
                    $pat_dir_func = $tbdir."/".$sigfile."/function";
                } elsif ($func eq "proj_function") {
                    $pat_dir_func = $projdir."/".$sigfile."/proj_function";
                } elsif ($func eq "") {
                    $pat_dir_func = $tbdir."/".$sigfile;
                }
                my $allpat = `ls "$pat_dir_func/" 2>/dev/null`;
                chop $allpat;
                my @link_dir=split(/\s+/,$allpat);
                if(-e "$worktb/$sigfile")
                { } else { mkdir "$worktb/$sigfile"; }
                foreach $linkfile (@link_dir)
                {
                    #system("echo linkfile: $linkfile");
                    #if(-e "$worktb/$sigfile/$func/$linkfile")
                    #    {  
                    #        system("rm -Rf $worktb/$sigfile/$func/$linkfile"); 
                    #    }
                    if(-e "$worktb/$sigfile/$func")
                    { } else { mkdir "$worktb/$sigfile/$func"; }
                    if (-e "$worktb/$sigfile/$func/$linkfile") {}
                    else {system("ln -sf $pat_dir_func/$linkfile $worktb/$sigfile/$func/$linkfile");}
                }
            }
        } else {
                if ($sigfile eq "proj_monitor") {
                    # coming from project path
                    $pat_dir_func = $projdir."/".$sigfile;
                } else {
                    $pat_dir_func = $tbdir."/".$sigfile;
                }
                my $allpat = `ls "$pat_dir_func/" 2>/dev/null`;
                chop $allpat;
                my @link_dir=split(/\s+/,$allpat);
                if(-e "$worktb/$sigfile")
                { } else { mkdir "$worktb/$sigfile"; }
                foreach $linkfile (@link_dir)
                {
                    if(-e "$worktb/$sigfile/$linkfile")
                        {  
                            system("rm -Rf $worktb/$sigfile/$linkfile"); 
                        }
                    if(-e "$worktb/$sigfile")
                    { } else { mkdir "$worktb/$sigfile"; }
                    if (-e "$worktb/$sigfile/$linkfile") {}
                    else {system("ln -sf $pat_dir_func/$linkfile $worktb/$sigfile/$linkfile");}
                }
        }
    }
 }
sub gensdffile {
    my($tbdir,$worktb) = @_;
    foreach $sigfile (@sdffile)
    {
        my $linkfile = $tbdir."/".$sigfile;
        if(-e $linkfile)
        {   #system("rm -Rf $worktb/$sigfile");
            system("cp $linkfile/* $worktb"); }
    }
 }
sub gentbcpfile {
    my($tbdir,$worktb) = @_;
    foreach $sigfile (@cpfile)
    {
        my $linkfile = $tbdir."/".$sigfile;
        if(-e $linkfile)
        {   system("rm -Rf $worktb/$sigfile");
            system("cp $linkfile $worktb/$sigfile"); }
    }
 }
sub gentbcpbin {
    my($tbdir,$worktb) = @_;
    foreach $sigfile (@cpbin)
    {
        my $linkfile = $tbdir."/".$sigfile;
        if(-e "$worktb/$sigfile")
        {} else { mkdir "$worktb/$sigfile"; }
        if(-e $linkfile)
        {    system("\\cp $linkfile/* $worktb/$sigfile/.");
             system("chmod -Rf 775 $worktb/$sigfile"); 
        }
    }
 }
sub gentbcpsdf {
    my($tbdir,$worktb) = @_;
    foreach $sigfile (@sdffile)
    {
        my $linkfile = $tbdir."/".$sigfile;
        if(-e "$worktb/$sigfile")
        {} else { mkdir "$worktb/$sigfile"; }
        if(-e $linkfile)
        {    system("\\cp $linkfile/* $worktb/$sigfile/.");
             system("chmod -Rf 775 $worktb/$sigfile"); 
        }
    }
 }
sub gentbprobefile {
    my($tbdir,$worktb,$config) = @_;
    my $linkfile = $tbdir."/probe.tcl";
    if($config eq "copy") {
        if(-e $linkfile) { 
            system("rm -Rf $worktb/probe.tcl");
            system("cp $linkfile $worktb/."); 
        }
    } elsif ($config eq "link") { 
        if(-e $linkfile) { 
            system("rm -Rf $worktb/probe.tcl");
            system("ln -s $linkfile $worktb/."); 
        }
    } elsif ($config eq "noprobe") {
        system("rm -Rf $worktb/probe.tcl");
        system("grep -v \"probe \" $linkfile > probe.tcl");
    } elsif ($config eq "local") {
        if(-e "$worktb/probe.tcl") {} 
        else {
            if(-e $linkfile) { system("cp $linkfile $worktb/."); }
        }    
    }
 }
sub gentoppatternfile {
    my($tbdir,$worktb) = @_;
    foreach $sigfile (@toppatternfile)
    {
        my $linkfile = $tbdir."/".$sigfile;
        if(-e $linkfile)
        {   if(-e "$worktb/$sigfile")
            {} else { 
                system("cp $linkfile $worktb/$sigfile");
            } 
        }
    }
 }
sub gentbconfigfile {
    my($tbdir,$worktb,$config) = @_;
    foreach $sigfile (@configfile)
    {
        my $linkfile = $tbdir."/config/".$sigfile;
        if(-e "$worktb/config")
        {} else { 
        mkdir "$worktb/config"; 
        }
        if(-e $linkfile)
        {
            if($config eq "copy") {
                system("\\cp -rLf $linkfile $worktb/config/."); 
                system("\\chmod 775 $worktb/config/$sigfile"); 
            } else {
                if(-e "$worktb/config/$sigfile")
                {} else
                {  system("\\cp -rLf $linkfile $worktb/config/."); 
                   system("\\chmod 775 $worktb/config/$sigfile"); 
                }
            }
        }
    }
    
    &getinfortbconfig($tbdir,$worktb);
    if($config eq "netlist") {
        my $tmpfile = "$worktb/config/netlisttmpconfig";
        if(-e "$tmpfile") {
            system("rm -Rf $tmpfile");
        }
        ## for old format without tbprojecttoplib
        if(!$topblocklib)
        {
            # 2024-08-08
            #if(-e "$work_dir/config/emy.env") {
                my $simEnvFile = "$work_dir/config/emy.env";
            #} else {
            #    my $simEnvFile = "$work_dir/config/si.env";
            #}

            #my $simtopcell = `grep simCellName $work_dir/config/si.env`;
            my $simtopcell = `grep simCellName $simEnvFile`;
            my @usrtopcell=split(/\"/,$simtopcell);
            if($usrtopcell[1])                       
            {   $topblockname=$usrtopcell[1];   }
            else
            {   $topblockname = $tbproj."TOP";  }
            
            #$simtopcell = `grep simLibName $work_dir/config/si.env`;
            $simtopcell = `grep simLibName $simEnvFile`;
            @usrtopcell=split(/\"/,$simtopcell);
            if($usrtopcell[1])                       
            {   $topblocklib=$usrtopcell[1];   }
            else
            {   $topblocklib = $tbproj."_top";  }
        }
        my $topcellname = "simCellName = "."\"".$topblockname."\"";
        my $topcelllib = "simLibName = "."\"".$topblocklib."\"";
        system("echo '$topcelllib' > $tmpfile");
        system("echo '$topcellname' >> $tmpfile");
        # 2024-08-08
        #if(-e "$worktb/config/emy.env") {
            system("grep -vE \"simLibName|simCellName\" $worktb/config/emy.env >> $tmpfile");
            system("rm -Rf $worktb/config/emy.env");
            system("mv $tmpfile $worktb/config/emy.env");
        #else {
        #    system("grep -vE \"simLibName|simCellName\" $worktb/config/si.env >> $tmpfile");
        #    system("rm -Rf $worktb/config/si.env");
        #    system("mv $tmpfile $worktb/config/si.env");
        #}

        system("echo  > $tmpfile");
 
        #open(CDSFILE, "$worktb/config/cds.lib") or die "can not open $worktb/config/cds.lib, $!";
        open(CDSFILE, "$worktb/config/lib.defs") or die "can not open $worktb/config/lib.defs";
        while(<CDSFILE>)
        {
            chop $_;
            my $fileline = $_;
            $fileline =~ s/\/$tbproj\//\/$tbproj\/\*/g;
            if($fileline eq $_) {
            } else {
                my @teststr=split(/\*/,$fileline);
                my @testsubstr=split(/\//,$teststr[1]);
                my $searchstr = $testsubstr[0];
                $_ =~ s/\/$tbproj\/$searchstr\//\/$tbproj\/$db_version\//g;
            }
            system("echo '$_' >> $tmpfile");
        }
        close(CDSFILE);
        system("rm -Rf $worktb/config/lib.defs_tmp");
        system("mv $tmpfile $worktb/config/lib.defs_tmp");
        #system("rm -Rf $worktb/config/cds.lib_tmp");
        #system("mv $tmpfile $worktb/config/cds.lib_tmp");
    }
}
sub getinfortbconfig {
    my($tbdir,$worktb) = @_;
    my @tbfileconfig = split(/\s+/,`grep dbversion $worktb/config/tbconfig`);
    my $topcellname = "simCellName = ";
    my $topcelllib = "simLibName = ";
    my $libname = "tbprojecttoplib";
    my $cellname = "tbprojecttopname";
    my $cellinsname = "blockhierachy";
    $db_version = $tbfileconfig[2];
    @tbfileconfig = split(/\s+/,`grep blockveification $worktb/config/tbconfig`);
    if(uc($tbfileconfig[2]) eq "YES") { 
        $verificationmode = "BLOCK"; 
    } else {
        $verificationmode = "FullChip"; 
    }
    if($verificationmode eq "BLOCK" ) {
        $libname = "blocklibname";
        $cellname = "blockcellname";
    } 
    @tbfileconfig = split(/\s+/,`grep $libname $worktb/config/tbconfig`);
    $topcelllib = $topcelllib."\"".$tbfileconfig[2]."\"";
    $topblocklib = $tbfileconfig[2];
    @tbfileconfig = split(/\s+/,`grep $cellname $worktb/config/tbconfig`);
    $topcellname = $topcellname."\"".$tbfileconfig[2]."\"";
    $topblockname = $tbfileconfig[2];
    @tbfileconfig = split(/\s+/,`grep $cellinsname $worktb/config/tbconfig`);
    $blockhierachy = $tbfileconfig[2];
}
sub rmlnfile {
    foreach $sigfile (@lnfile)
    {
        my $linkfile = $sigfile;
        if(-e $linkfile)
        {  system("rm -Rf $linkfile"); }
    }
 }
sub rmpatternsfile {
    foreach $sigfile (@patterns)
    {
        my $linkfile = $sigfile;
        if(-e $linkfile)
        {  system("rm -Rf $linkfile"); }
    }
 }
sub genrunfile {
    my($withq, $localrundir) = @_;
    open(RUNFILE, ">verilogrun");
    print RUNFILE ("#!/bin/csh -f\n\n");
    print RUNFILE ("rm -Rf *.fsdb\n");
    if ($msierunusr) {}
    else{
    print RUNFILE ("rm -Rf $simlib\n\n");}
    print RUNFILE ("setenv VERDI_HOME /apps/synopsys/verdi_vL-2016.06-SP2-4\n");
    print RUNFILE ("setenv LD_LIBRARY_PATH \$VERDI_HOME/share/PLI/IUS/LINUX64:\$LD_LIBRARY_PATH\n");
    print RUNFILE ("setenv LD_LIBRARY_PATH \$VERDI_HOME/share/PLI/IUS/LINUX64/boot:\$LD_LIBRARY_PATH\n");
    print RUNFILE ("setenv FSDB_STRING 1\n");
    print RUNFILE ("set GLOBAL_SEED = $gseed\n\n");
    print RUNFILE ("$simulator \\\n");
    print RUNFILE ("        +access+rwc +sv \\\n");

    if($withq eq "queue")
    {
        if($usrlocal) {}
        elsif ($msierunusr||$msiebuildusr) {}
        else {
            if($localrundir)
            {  if ($simulator eq "xrun") {print RUNFILE ("        +xmlibdirpath+$localrundir \\\n"); }
               else                      {print RUNFILE ("        +nclibdirpath+$localrundir \\\n"); }
            }
        }
    }

    ########## for msie ##########   
    if($msiebuildusr)
    {           
        print RUNFILE (" -clean \\\n");
        print RUNFILE (" -automsie \\\n");
        print RUNFILE (" -addincrtop TOP \\\n");
        if ($usesdf eq "yes") { 
           print RUNFILE (" -sdf_cmd_file sdf.cmd\\\n"); 
        }
     }
    if($msierunusr)
    {
        print RUNFILE (" -automsie \\\n");
        print RUNFILE (" -negdelay \\\n");
        print RUNFILE (" -msie_usepartitionfile partition.txt\\\n");
        if ($usesdf eq "yes") { 
           print RUNFILE (" -sdf_cmd_file sdf.cmd\\\n"); 
        }
     }
    ##############################  

    ########## for xrun ##########   
    if ($simulator eq "xrun") { 
       print RUNFILE ("        +xm64bit \\\n");
       print RUNFILE ("        +xmnowarn+UNOPFD \\\n");
       print RUNFILE ("        +xmnowarn+UNOPCH \\\n");
       print RUNFILE ("        +xmnowarn+VPI \\\n");
       if ($vpsusr) {}
       else {print RUNFILE ("        +xmnostdout \\\n");}
       #print RUNFILE ("        +xmnostdout \\\n");
       print RUNFILE ("        +xmtypdelays \\\n");
       print RUNFILE ("        +xmlicq \\\n");
       print RUNFILE ("        +xmsdf_verbose \\\n");
       print RUNFILE ("        +xmsdf_nocheck_celltype \\\n");

    }
    else {
       print RUNFILE ("        +nc64bit \\\n");
       print RUNFILE ("        +ncnowarn+UNOPFD \\\n");
       print RUNFILE ("        +ncnowarn+UNOPCH \\\n");
       print RUNFILE ("        +ncnowarn+VPI \\\n");
       if ($vpsusr) {}
       else {print RUNFILE ("        +ncnostdout \\\n");}
       #print RUNFILE ("        +ncnostdout \\\n");
       print RUNFILE ("        +nctypdelays \\\n");
       print RUNFILE ("        +nclicq \\\n");   
       print RUNFILE ("        +ncsdf_verbose \\\n");
       print RUNFILE ("        +ncsdf_nocheck_celltype \\\n");
    }
    ##############################  

    print RUNFILE ("        +notimingchecks \\\n");

    if($debugusr)
    {
        print RUNFILE ("        -linedebug \\\n");
        print RUNFILE ("        -status \\\n");
        print RUNFILE ("        -gateloopwarn \\\n");
    }

    if($ncconfusr)
    {
        foreach $sigdef (@conflist)
        {   print RUNFILE ("        $sigdef \\\n");
        }
    }
    #print RUNFILE ("        -w \\\n");

    #print RUNFILE ("        -q \\\n");
    print RUNFILE ("        -disable_sem2009 \\\n");
    print RUNFILE ("        -seed \$GLOBAL_SEED \\\n");
    print RUNFILE ("        +define+GLOBAL_SEED=\$GLOBAL_SEED \\\n");
    foreach $bmname (@bmlist)
    {
        $bmname = uc($bmname);
        print RUNFILE ("        +define+$bmname \\\n");
    }
    if($frequsr)
    {
        print RUNFILE ("        +define+TS_$frequsr \\\n");
    }
    if($defusr)
    {
        foreach $sigdef (@deflist)
        {   print RUNFILE ("        +define+$sigdef \\\n");
            if($sigdef eq "NOCHIP") 
            {   $nochipconfig = "yes"; }
            if($sigdef eq "ANALOGVEC") 
            {   $deincworklib = "yes"; }
        }
    }
    if($plususr)
    {
        foreach $sigdef (@pluslist)
        {   print RUNFILE ("        +$sigdef \\\n");
        }
    }

    if (-e $regdeffile)
    {
        foreach $sigdef (@definelist)
        {   
            #$sigdef =~ s/\s//g;
            if ($sigdef =~ /\=/)
                {print RUNFILE ("        +$sigdef \\\n");}
            else {print RUNFILE ("        +define+$sigdef \\\n");}
        }
    }

    my $projname = $tbproj."F";
    my $p_name = uc($tbproj);
    $projname = uc($projname);
    print RUNFILE ("        +define+PROJECTNAME=$duttopcell \\\n");
    print RUNFILE ("        +define+PROJ_NAME=\\\"$projname\\\" \\\n");
    print RUNFILE ("        +define+$p_name \\\n");
    if($nochipconfig eq "no")
    {   
        if(-e "libs")
        {
            my @libfile = split(/\s+/,`ls libs/`);
            foreach $siglib (@libfile)
            {   $siglib =~ s/libs\///g;
                print RUNFILE ("        -v libs/$siglib \\\n");
            }
        }
    }
    #print RUNFILE ("        +define+ANALOGVEC \\\n");
    #print RUNFILE ("        +loadpli1=debpli:novas_pli_boot \\\n");
    print RUNFILE ("        +fsdb+parameter=on \\\n");
    print RUNFILE ("        +fsdb+all=on \\\n");
    #print RUNFILE ("        +fsdb+functions \\\n");
    #print RUNFILE ("        +fsdb+string \\\n");
    #print RUNFILE ("        +fsdb+strength \\\n");
    if($regbusr)
    {    print RUNFILE ("        +define+DUALCHANNEL \\\n"); }
    if($nochipconfig eq "no")
    {   if(-e "$work_dir/config/tbconfig")
        {
            my @netlistconfig = split(/\s+/,`grep netlistversion $work_dir/config/tbconfig`);
            my $netlistversion = $netlistconfig[2];
            print RUNFILE ("        +incdir+$work_dir/netlist/$netlistversion \\\n");
            my @sdfconfig = split(/\s+/,`grep chipsdffile $work_dir/config/tbconfig`);
            if($sdfconfig[2] ne "")
            {
               my $sdffile_name = $sdfconfig[2];
               my $sdffile = $work_dir."/netlist/".$netlistversion."/"."pt_dir"."/"."$sdffile_name";
               if (-e $sdffile)
               {
                   print RUNFILE ("        +define+SDFLOCATION=\\\"$sdffile\\\" \\\n");
               }
               else
               {
                   { print "NO sdf exist in pt_dir!!! NO sdf exist in pt_dir!!!"; }
               }
            }
        }
        print RUNFILE ("        +define+POWERTBSIG=TOP.Share_pin_if.PWR \\\n");
    }
    if($verificationmode eq "BLOCK") {
        print RUNFILE ("        $blocktopsimfile \\\n");
    } else {
        print RUNFILE ("        top.sv \\\n");
    }
    #  add by zhangyi 
    if($covusr)
    {
    #print RUNFILE (" -coverage line+branch+cond+fsm+tgl+assert+functional  +nccov_cgsample \\\n");
    print RUNFILE (" +define+COVERAGE  \\\n");
    print RUNFILE (" -coverage functional +nccov_cgsample +nccoverage+toggle \\\n");
    }
    print RUNFILE ("        -input probe.tcl\n");
    close (RUNFILE);
    system("chmod +x verilogrun");
}
sub rmworklib {
    if($noprobeusr)
    {
       if(-e $simlib)
       {  system("rm -Rf $simlib"); }
    }
    if($deincworklib eq "yes")
    {
       if(-e $simlib)
       {  system("rm -Rf $simlib"); }
    }
    if(-e "verilogrun")
    {  #system("rm -Rf verilogrun"); 
    }

    system("rm -Rf *_sdf.log");
    system("rm -Rf *.sdf.gz");
    system("rm -Rf *.sdf.gz.X");
 }
sub gensdfrunfile {
    open(SDFRUNFILE, ">sdfrun");
    print SDFRUNFILE ("#!/bin/csh -f\n\n");
    print SDFRUNFILE ("setenv genSdfFileName Chip.sdf\n");
    print SDFRUNFILE ("virtuoso -nograph -replay genSDF.play -log ./runBatchSDF.log\n");
    print SDFRUNFILE ("unsetenv genSdfFileName\n");
    close (SDFRUNFILE);
    system("chmod +x sdfrun");
}
sub netlistrunfile {
    open(NETLISTRUNFILE, ">netlistrun");
    print NETLISTRUNFILE ("#!/bin/csh -f\n\n");
    print NETLISTRUNFILE ("setenv CDS_Netlisting_Mode Digital\n");
    print NETLISTRUNFILE ("si -batch -command netlist -cdslib ./cds.lib > si.log\n");
    print NETLISTRUNFILE ("unsetenv CDS_Netlisting_Mode\n");
    close (NETLISTRUNFILE);
    system("chmod +x netlistrun");
}
sub genptverilognetlist {
    my $delFlag = 0;
    open(PT, ">netlist_pt") or die $!;
    open(FH, "<netlist") or die "cannot open netlist - $netlist";
    while(<FH>) {
      chomp;
      # case1: delete line like: 'cellName (xx) instName' & 'cellName #(xx) instName'
      next if /^\s*\S+\s+#?\(.*;\s*$/;  ## single line
      if($delFlag == 0 && /^\s*\S+\s+#?\(/) {  ## multiple lines
        $delFlag = 1;
        next;
      }elsif($delFlag == 1 && $_ !~ /;\s*$/) {
        next;
      }elsif($delFlag == 1 && /;\s*$/) {
        $delFlag = 0;
        next;
      }
      # case2: delete line between 'specify ... endspecify'
      next if /^\s*specify/i;
      next if /^\s*specparam/i;
      next if /^\s*endspecify/i;
      # case3: delete line 'include ... cds_alias.v';
      next if /include.*cds_alias\.v/i;
      next if /^\s*cds_alias/i;
      print PT "$_\n";
    }
    close PT;
    close FH; 
}
#sub netlistwaitprogress {
#    my($workdir,$logfile,$netlisttype) = @_;
#    my $netlistdoneinf = "Beginning netlist configuration information";
#    my $netlistendinf = "End netlisting";
#    my $eatherendinf = "0 errors";
#    my $aethernetlisterr = "NETLIST ERROR";
#    my $aethercrash = "ERROR: SEGV(11)";
#    my $netlistsearch = "";
#    my $netlisttimecount = 0;
#    while (1)
#    {
#        sleep 120;
#        if(-e "$workdir/$logfile")  {
#            if(`grep -E '$netlistdoneinf|$netlistendinf' $workdir/$logfile`)
#            {
#                if($netlisttype eq "SIMNetlist")
#                {   print "Netlist is done\n";   }
#                last;
#            }
#        }
#        $netlisttimecount++;
#        if($netlisttimecount>70)
#        {
#            print "Netlist progress is abnormal! Please kill progress and retry !\n";
#            last;
#        }
#    }
#}
# jack: 等待 netlist 文件完全写完整（大小连续稳定 + 末尾有 endmodule），确保 netlist_pt 在 netlist 之后生成
sub wait_netlist_complete {
    my($file) = @_;
    my $lastsz  = -1;
    my $stable  = 0;
    my $poll    = 0;
    while($poll < 90) {              # 最多等 90*10s = 15 分钟
        sleep 10;
        $poll++;
        my $sz = (-s $file) ? (-s $file) : 0;
        my $has_end = 0;
        if($sz > 0) {
            open(my $fh, "<", $file) or next;
            $fh->seek(0, 2);
            my $pos = $fh->tell();
            $fh->seek(($pos > 120) ? ($pos-120) : 0, 0);
            my $tail = "";
            read($fh, $tail, 120);
            close($fh);
            $has_end = 1 if($tail =~ /endmodule/i);
        }
        if($sz == $lastsz && $has_end) { $stable++; }
        else                           { $stable = 0; }
        $lastsz = $sz;
        if($stable >= 3) {
            print "netlist [$file] fully written (size=$sz). Proceed to netlist_pt.\n";
            return 1;
        }
    }
    print "Warning: netlist [$file] not confirmed complete; force proceed.\n";
    return 0;
}
sub netlistwaitprogress {
    my($workdir,$logfile,$netlisttype) = @_;
    # 2024-08-08
    #my $netlistdoneinf = "Beginning netlist configuration information";
    #my $netlistendinf = "End netlisting";
    my $netlistdoneinf = "";
    my $netlistendinf  = "Messages:";
    my $eatherendinf = "0 errors";
    my $aethernetlisterr = "NETLIST ERROR";
    my $aethercrash = "ERROR: SEGV(11)";
    my $netlistsearch  = "";
    my $netlisttimecount = 0;
    my $testflag = "Exporting beginning";
    while (1)
    {
        sleep 120;
        if(-e "$workdir/$logfile")  {
            if(`grep -E '$eatherendinf' $workdir/$logfile`)
     #       if(`grep -E "^Messages:" $workdir/$logfile`)
            {
                if($netlisttype eq "SIMNetlist")
                   {  print "Netlist is done\n"; }
                last;
            }
            elsif(`grep -E '$aethernetlisterr|$aethercrash' $workdir/$logfile`){
                if($netlisttype eq "SIMNetlist")
                    {  print "Netlist is failed, pls check $workdir/$logfile\n"; }

                last;
		}
            elsif(`grep -E '$netlistendinf' $workdir/$logfile`){
                if($netlisttype eq "SIMNetlist")
                   {  print "Netlist is failed, pls check $workdir/$logfile\n"; }

		last;
		}
        }
        $netlisttimecount++;
        if($netlisttimecount>50)
        {
            print "Netlist progress is abnormal! Please kill progress and retry !\n";
            last;
        }
    }
}
sub genptsdftcl {
    my($filename,$filtername) = @_;
    my $filenameint = $filename."tttt";
    open(SDFTCLFILE, ">$filenameint");
    open(SDFTCLFILETMP,"$filename") or die "can not open $filename $!";
    while(<SDFTCLFILETMP>)
    {
        chop $_;
        my $sdffileline = $_;
        $sdffileline =~ s/ $filtername/ /g;
        $sdffileline =~ s/\{$filtername/\{/g;
        print SDFTCLFILE ("$sdffileline\n");
    }
    close(SDFTCLFILETMP);
    close (SDFTCLFILE);

    system("rm -Rf $filename");
    system("mv $filenameint $filename");
}

# sub simrc_add0dlygatecells {
#   my ($simrcFile) = @_;
#   my $libdir = "/proj/$tbproj/$db_version/libs";
#   my @dlyglist = `find $libdir -mindepth 2 -maxdepth 2 -name "dlyg0*" |grep -v ut |grep -v auto |grep -v work`;
#   my $short;
#   foreach my $path (@dlyglist) {
#     chomp($path);
#     $path =~ s/.*\/libs\///;
#     my ($lib, $cell) = split /\//, $path;
#     if(!$short) {
#       $short = "(\"$lib\" \"$cell\" \"symbol\" \"(short(A Y))\")";
#     }else{
#       $short .= " (\"$lib\" \"$cell\" \"symbol\" \"(short(A Y))\")";
#     }
#   }
#   open(RC, "<$simrcFile") or die $!;
#   open(NEW, ">$simrcFile.modify") or die $!;
#   while(<RC>) {
#     chomp;
#     if(/^\s*hnlUserMultiTermShortCVList\s*=\s*\`\((.*)/) {
#       print NEW "  hnlUserMultiTermShortCVList=`($short $1\n";
#       next;
#     }print NEW $_,"\n";
#   }
#   close NEW;
#   close RC;
#   system("mv -f $simrcFile.modify $simrcFile");
# }
sub simrc_add0dlygatecells {
  my ($simrcFile) = @_;
  my $libdir = "/proj/$tbproj/$db_version/libs";
  my @dlyglist = `find $libdir -mindepth 2 -maxdepth 2 -name "dlyg0*" |grep -v ut |grep -v auto |grep -v work`;
  my $short;
  foreach my $path (@dlyglist) {
    chomp($path);
    $path =~ s/.*\/libs\///;
    my ($lib, $cell) = split /\//, $path;
    # 2024-08-08
    if(!$short) {
        $short = "($lib/$cell short(A Y))"
    } else {
        $short .= ",($lib/$cell short(A Y))"
    }
    #if(!$short) {
    #  $short = "(\"$lib\" \"$cell\" \"symbol\" \"(short(A Y))\")";
    #}else{
    #  $short .= " (\"$lib\" \"$cell\" \"symbol\" \"(short A Y))\")";
    #}
  }
  open(RC, "<$simrcFile") or die $!;
  open(NEW, ">$simrcFile.modify") or die $!;
  while(<RC>) {
    chomp;
    if(/^\s*hnlUserMultiTermShortCVList\s*=\s*\`\((.*)/) {
      print NEW "  hnlUserMultiTermShortCVList=`($short $1\n";
      next;
    } elsif(/^[ \t]*emp-multi-short-cell-list[ \t]*=[ \t]*\"([^"]+)\"/) {
      print NEW "emp-multi-short-cell-list=\"$short,$1\"\n";
      next;
    }
    print NEW $_,"\n";
  }
  close NEW;
  close RC;
  system("mv -f $simrcFile.modify $simrcFile");
}

sub post_layout_sdf_modify {
  my ($sdfFile) = @_;
  open(SDF, "<$sdfFile") or die $!;
  open(OUT, ">$sdfFile.modify") or die $!;
  while(<SDF>) {
    chomp;
    if(/^\s*link_design\s+/i) {
      print OUT "$_\n\n";
      foreach my $spf (sort keys %spfinfo) {
        if(!-e $spf) {
          print "[ERROR]: spf file not exist - $spf\n";
          exit 1;
        }
        if($spfinfo{$spf} eq "fullchip") {
          print OUT "read_parasitics -complete_with zero -verbose -keep_capacitive_coupling $spf\n";
        }elsif($spfinfo{$spf} =~ /\s/) {  ## xx.spf -> I_A1 I_A2
          my $hierpath = $spfinfo{$spf};
          $hierpath = "{".$hierpath."}";
          print OUT "read_parasitics -path $hierpath -complete_with zero -verbose -keep_capacitive_coupling $spf\n";
        }else{ ## xx.spf -> I_PERI0
          print OUT "read_parasitics -path $spfinfo{$spf} -complete_with zero -verbose -keep_capacitive_coupling $spf\n";
        }
      }
      print OUT "report_annotated_parasitics -list_not_annotated -pin_to_pin_nets -max_nets 30000000\n"; ## print BA fail info
      next;
    }
    print OUT "$_\n";
  }
  close OUT;
  close SDF;
  system("mv -f $sdfFile.modify $sdfFile");
}

sub simrc_modification {
  my ($simrcFile) = @_;
  if($mergeNormal && $mergeTsv) {
    print "[ERROR]: cannot specify '--merge_normal' & '--merge_tsv' at same time!!!\n";
    exit 1;
  }
  # 2024-08-08
  if($mergeNormal) {
    # system("sed -i 's#\"parasiticRC2\"#\"parasiticRC2\" \"switch_NORMAL\"#' $simrcFile");
    system("sed -i 's#TECHLIB/parasiticRC2,#TECHLIB/parasiticRC2,TECHLIB/switch_NORMAL,#' $simrcFile");
  }
  if($mergeTsv) {
    #system("sed -i 's#\"parasiticRC2\"#\"parasiticRC2\" \"switch_TSV\"#' $simrcFile");
    system("sed -i 's#TECHLIB/parasiticRC2,#TECHLIB/parasiticRC2,TECHLIB/switch_TSV,#' $simrcFile");
  }
}



