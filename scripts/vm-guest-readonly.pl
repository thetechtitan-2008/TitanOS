#!/usr/bin/env perl
# Type only fixed, read-only diagnostics into an already-open TitanOS tty2.
# Do not use on host terminal, installer or another person's session.
use strict;
use warnings;
use IO::Socket::UNIX;
use FindBin qw($Bin);
use Cwd qw(abs_path);
use Time::HiRes qw(usleep);

my %commands = (
    probe => 'pwd',
    display => 'DISPLAY=:0 xrandr',
    display_scale => 'xfconf-query -c xsettings -p /Gdk/WindowScalingFactor',
    renderer => 'DISPLAY=:0 glxinfo -B',
    theme_current => 'cat /home/titan/.local/state/titanos/appearance-current.json',
    theme_assets => 'python3 /usr/local/share/titanos/appearance.py --validate',
    theme_wm => 'xfconf-query -c xfwm4 -p /general/theme',
    processes => 'ps -eo comm',
    memory => 'free -h',
    zram_swap => 'cat /proc/swaps',
    guest_boot_time => 'systemd-analyze time',
    software_version => 'gnome-software --version',
    files_version => 'thunar --version',
    browser_version => 'firefox-esr --version',
    editor_version => 'mousepad --version',
    xorg_vt => 'ps -C Xorg -o args',
    pkg_service => 'systemctl is-active packagekit',
    pkg_repos => 'pkcon get-repo-list',
    pkg_journal => 'journalctl -b --no-pager -u packagekit -n 12',
    dm_journal => 'journalctl -b --no-pager -u lightdm -n 12',
    kernel_journal => 'journalctl -b --no-pager -k -p warning -n 12',
    cowsay_status => 'dpkg -s cowsay',
    cowsay_run => '/usr/games/cowsay TitanOS',
    uptime => 'uptime -p',
    pkcon_root_journal => 'sudo -n journalctl -b --no-pager -u packagekit -n 12',
    dm_root_journal => 'sudo -n journalctl -b --no-pager -u lightdm -n 12',
    kernel_root_journal => 'sudo -n journalctl -b --no-pager -k -p warning -n 12',
    guest_network => 'nmcli general status',
    wallpaper_properties => 'xfconf-query -c xfce4-desktop -lv',
    wallpaper_session_bus => 'DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus xfconf-query -c xfce4-desktop -lv',
    session_bus => 'ls -l /run/user/1000/bus',
    wallpaper_active => 'xfconf-query -c xfce4-desktop -p /backdrop/screen0/monitorVirtual-1/workspace0/last-image',
);
my $action = $ARGV[0] // '';
die "Use: probe, display, display_scale, renderer, theme_current, theme_assets, theme_wm, processes, memory, software_version, files_version, browser_version, editor_version, xorg_vt, pkg_service, pkg_repos, guest_network, wallpaper_properties, wallpaper_active (guest tty2 only)\n"
    unless exists $commands{$action};
my $root = abs_path("$Bin/..");
my $socket = IO::Socket::UNIX->new(
    Type => SOCK_STREAM, Peer => "$root/.vm-state/qmp.sock"
) or die "Guest QMP unavailable: $!";
$socket->autoflush(1);
$SIG{ALRM} = sub { die "Guest QMP response timed out\n" };
alarm 90;

sub response {
    while (my $line = <$socket>) {
        next if $line =~ /"event"\s*:/;
        die "Guest QMP error: $line" if $line =~ /"error"\s*:/;
        return;
    }
    die "Guest QMP connection closed\n";
}
sub execute {
    print $socket shift, "\n";
    response();
}
response();
execute('{"execute":"qmp_capabilities"}');

sub send_keys {
    my @keys = @_;
    my $json = '{"execute":"send-key","arguments":{"keys":[' .
        join(',', map { '{"type":"qcode","data":"' . $_ . '"}' } @keys)
        . '],"hold-time":75}}';
    execute($json);
    usleep(350000); # Avoid lost characters under 1440p TCG guest load.
}
send_keys('ctrl', 'u'); # Clear incomplete diagnostic text after guest lag.
for my $char (split //, $commands{$action}) {
    if ($char =~ /^[A-Z]$/) {
        send_keys('shift', lc($char));
    } elsif ($char =~ /^[a-z0-9]$/) {
        send_keys($char);
    } elsif ($char eq ' ') {
        send_keys('spc');
    } elsif ($char eq '=') {
        send_keys('equal');
    } elsif ($char eq ':') {
        send_keys('shift', 'semicolon');
    } elsif ($char eq '-') {
        send_keys('minus');
    } elsif ($char eq '_') {
        send_keys('shift', 'minus');
    } elsif ($char eq '.') {
        send_keys('dot');
    } elsif ($char eq '/') {
        send_keys('slash');
    } else {
        die "Unsupported guest diagnostic key\n";
    }
}
send_keys('ret');
alarm 0;
print "Sent read-only tty2 diagnostic: $action\n";
