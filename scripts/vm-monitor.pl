#!/usr/bin/env perl
use strict;
use warnings;
use IO::Socket::UNIX;
use FindBin qw($Bin);
use Cwd qw(abs_path);
my $root = abs_path("$Bin/..");
my $socket = IO::Socket::UNIX->new(Type => SOCK_STREAM,
    Peer => "$root/.vm-state/qmp.sock") or die "QMP unavailable: $!";
$socket->autoflush(1);
$SIG{ALRM} = sub { die "QMP timed out\n" };
alarm 15;
sub response {
    while (my $line = <$socket>) {
        next if $line =~ /"event"\s*:/;
        print $line;
        die "QMP command failed\n" if $line =~ /"error"\s*:/;
        return;
    }
    die "QMP closed\n";
}
sub execute {
    print $socket shift, "\n";
    response();
}
response();
execute('{"execute":"qmp_capabilities"}');
my $action = $ARGV[0] // "status";
if ($action eq "status") {
    execute('{"execute":"query-status"}');
    execute('{"execute":"query-kvm"}');
} elsif ($action eq "screenshot") {
    execute('{"execute":"screendump","arguments":{"filename":"' .
        $root . '/.vm-state/screen.png","format":"png"}}');
} elsif ($action eq "enter") {
    execute('{"execute":"send-key","arguments":{"keys":[{"type":"qcode","data":"ret"}]}}');
} elsif ($action eq "tty1" || $action eq "tty2" || $action eq "tty7") {
    # Diagnostic virtual-terminal switch only; no credential entry or host input.
    my $target = $action eq "tty1" ? "f1" : ($action eq "tty2" ? "f2" : "f7");
    execute('{"execute":"send-key","arguments":{"keys":[' .
        '{"type":"qcode","data":"ctrl"},' .
        '{"type":"qcode","data":"alt"},' .
        '{"type":"qcode","data":"' . $target . '"}]}}');
} elsif ($action eq "powerdown") {
    execute('{"execute":"system_powerdown"}');
} elsif ($action eq "quit") {
    execute('{"execute":"quit"}');
} else {
    die "Use status, screenshot, enter, tty1, tty2, tty7, powerdown or quit\n";
}
alarm 0;
