#!/usr/bin/env perl
# Start the genuine GNOME Software GUI inside an isolated, running TitanOS
# live guest on tty2. Allowlisted action; never executes on the host shell,
# installs packages, writes drives, or types credentials.
use strict;
use warnings;
use IO::Socket::UNIX;
use FindBin qw($Bin);
use Cwd qw(abs_path);
use Time::HiRes qw(usleep);
die "Usage: vm-guest-ui-smoke.pl software\n" unless (@ARGV == 1 && $ARGV[0] eq "software");

my $root = abs_path("$Bin/..");
my $sock = IO::Socket::UNIX->new(
    Type => SOCK_STREAM, Peer => "$root/.vm-state/qmp.sock")
    or die "Isolated guest QMP not running: $!\n";
$sock->autoflush(1);
$SIG{ALRM} = sub { die "QMP guest input timed out\n" };
alarm 90;

sub response {
    while (my $line = <$sock>) {
        next if $line =~ /"event"\s*:/;
        die "QMP refused command: $line\n" if $line =~ /"error"\s*:/;
        return;
    }
    die "QMP closed unexpectedly\n";
}
sub send_command {
    print $sock shift, "\n";
    response();
}
response();
send_command('{"execute":"qmp_capabilities"}');

sub key {
    my @codes = @_;
    my $keys = join(',', map { '{"type":"qcode","data":"' . $_ . '"}' } @codes);
    send_command('{"execute":"send-key","arguments":{"keys":[' . $keys . '],"hold-time":45}}');
    usleep(140000);
}
my $command = 'DISPLAY=:0 gnome-software';
for my $char (split //, $command) {
    if ($char =~ /^[A-Z]$/) { key("shift", lc($char)); }
    elsif ($char =~ /^[a-z0-9]$/) { key($char); }
    elsif ($char eq ' ') { key('spc'); }
    elsif ($char eq ':') { key('shift', 'semicolon'); }
    elsif ($char eq '=') { key('equal'); }
    elsif ($char eq '-') { key('minus'); }
    else { die "Unapproved key request\n"; }
}
key('ret');
alarm 0;
print "Requested GNOME Software window in disposable guest; verify GUI screenshot.\n";
