#!/usr/bin/env perl
# Change ONLY the disposable LIVE guest desktop through its existing Alt+F2
# run dialog. Fixed commands only; no host shell, disk, credentials or writes.
use strict;
use warnings;
use IO::Socket::UNIX;
use FindBin qw($Bin);
use Cwd qw(abs_path);
use Time::HiRes qw(usleep);

my %commands = (
    obsidian => 'python3 /usr/local/share/titanos/appearance.py --apply obsidian',
    aurora   => 'python3 /usr/local/share/titanos/appearance.py --apply aurora',
    pearl    => 'python3 /usr/local/share/titanos/appearance.py --apply pearl',
    imperial => 'python3 /usr/local/share/titanos/appearance.py --apply imperial',
    cosmos   => 'python3 /usr/local/share/titanos/appearance.py --apply cosmos',
    restore  => 'python3 /usr/local/share/titanos/appearance.py --restore',
    panel    => 'python3 /usr/local/share/titanos/appearance.py',
    welcome  => 'python3 /usr/local/share/titanos/welcome.py',
    display_4k => 'xrandr -s 3840x2160',
    display_1080 => 'xrandr -s 1920x1080',
    scale_2 => 'xfconf-query -c xsettings -p /Gdk/WindowScalingFactor -n -t int -s 2',
    scale_1 => 'xfconf-query -c xsettings -p /Gdk/WindowScalingFactor -s 1',
);
my $action = shift @ARGV // '';
die "Use an allowlisted TitanOS appearance or display action only\n"
    unless exists $commands{$action} && @ARGV == 0;
my $root = abs_path("$Bin/..");
my $sockpath = "$root/.vm-state/qmp.sock";
die "No disposable guest VM socket\n" unless -S $sockpath;
my $sock = IO::Socket::UNIX->new(Type => SOCK_STREAM, Peer => $sockpath)
    or die "QMP guest unavailable: $!\n";
$sock->autoflush(1);
$SIG{ALRM} = sub { die "Guest input timeout\n" };
alarm 90;
sub response {
    while (my $line = <$sock>) {
        next if $line =~ /"event"\s*:/;
        die "QMP rejected key: $line\n" if $line =~ /"error"\s*:/;
        return;
    }
    die "Guest QMP disconnected\n";
}
sub send_command {
    print $sock shift, "\n";
    response();
}
sub key {
    my @codes = @_;
    my $json = join(',', map { '{"type":"qcode","data":"' . $_ . '"}' } @codes);
    send_command('{"execute":"send-key","arguments":{"keys":[' . $json . '],"hold-time":60}}');
    usleep(250000);
}
response();
send_command('{"execute":"qmp_capabilities"}');
# This shortcut runs INSIDE the current live Xfce graphical user session.
key('esc'); # Dismiss an earlier run dialog, if any.
usleep(350000);
key('alt', 'f2');
usleep(1750000); # Allow the run dialog to focus its entry before typing.
key('ctrl', 'a');
usleep(350000);
for my $c (split //, $commands{$action}) {
    if ($c =~ /^[A-Z]$/) { key('shift', lc($c)) }
    elsif ($c =~ /^[a-z0-9]$/) { key($c) }
    elsif ($c eq ' ') { key('spc') }
    elsif ($c eq '/') { key('slash') }
    elsif ($c eq '.') { key('dot') }
    elsif ($c eq '-') { key('minus') }
    else { die "Unsupported fixed command character" }
}
key('ret');
alarm 0;
print "Sent allowlisted $action to disposable live desktop. Inspect screenshot and verify guest state.\n";
