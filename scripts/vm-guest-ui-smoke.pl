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
# The live user is UID 1000. tty2 has a separate login environment from
# Xfce's graphical session; use the existing per-user systemd bus explicitly
# so Xfconf changes notify the active xfdesktop instead of an auto-launched
# isolated D-Bus daemon. This is guest-only test input, never host execution.
my $theme_bus = 'DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus';
my %allowlisted = (
    software => "DISPLAY=:0 gnome-software",
    software_center => "DISPLAY=:0 python3 /usr/local/share/titanos/software_center.py",
    graphics_qualifier => "DISPLAY=:0 python3 /usr/local/share/titanos/qualify-stage5-graphics.py --benchmark 8",
    picom_enable => "$theme_bus python3 /usr/local/share/titanos/picom-session.py enable",
    picom_disable => "$theme_bus python3 /usr/local/share/titanos/picom-session.py disable",
    appearance => "DISPLAY=:0 python3 /usr/local/share/titanos/appearance.py",
    files => "DISPLAY=:0 thunar",
    media_player => "DISPLAY=:0 parole",
    image_viewer => "DISPLAY=:0 ristretto",
    calculator => "DISPLAY=:0 galculator",
    calendar => "DISPLAY=:0 gsimplecal",
    theme_original => "$theme_bus python3 /usr/local/share/titanos/appearance.py --apply original",
    theme_obsidian => "$theme_bus python3 /usr/local/share/titanos/appearance.py --apply obsidian",
    theme_aurora => "$theme_bus python3 /usr/local/share/titanos/appearance.py --apply aurora",
    theme_pearl => "$theme_bus python3 /usr/local/share/titanos/appearance.py --apply pearl",
    theme_imperial => "$theme_bus python3 /usr/local/share/titanos/appearance.py --apply imperial",
    theme_cosmos => "$theme_bus python3 /usr/local/share/titanos/appearance.py --apply cosmos",
    # This changes only a disposable guest user preference, not its host.
    # Useful to check GTK4/libadwaita dark-mode consistency with Xfce.
    prefer_dark => "gsettings set org.gnome.desktop.interface color-scheme prefer-dark",
    read_dark => "gsettings get org.gnome.desktop.interface color-scheme",
    # Test a guest-advertised mode on an isolated diskless VM only. Can revert.
    display_1440 => "DISPLAY=:0 xrandr --output Virtual-1 --mode 2560x1440",
    display_1080 => "DISPLAY=:0 xrandr --output Virtual-1 --mode 1920x1080",
    # Diagnostic-only legacy fallback repair in a disposable live guest.
    wallpaper_legacy => "xfconf-query -c xfce4-desktop -p /backdrop/screen0/monitor0/last-image -s /usr/share/backgrounds/titanos/cinematic-blackhole.png",
    desktop_reload => "xfdesktop --reload",
    wallpaper_legacy_path => "xfconf-query -c xfce4-desktop -p /backdrop/screen0/monitor0/image-path -s /usr/share/backgrounds/titanos/cinematic-blackhole.png",
);
die "Usage: vm-guest-ui-smoke.pl software|software_center|graphics_qualifier|picom_enable|picom_disable|appearance|files|media_player|image_viewer|calculator|calendar|theme_original|theme_obsidian|theme_aurora|theme_pearl|theme_imperial|theme_cosmos|prefer_dark|read_dark|display_1440|display_1080|wallpaper_legacy|wallpaper_legacy_path|desktop_reload\n"
    unless (@ARGV == 1 && exists $allowlisted{$ARGV[0]});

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
    send_command('{"execute":"send-key","arguments":{"keys":[' . $keys . '],"hold-time":75}}');
    usleep(300000); # Slow TCG graphics must not drop guest keystrokes.
}
key('ctrl', 'c'); # Stop any previous foreground GUI command in this disposable tty.
usleep(400000);
key('ctrl', 'u'); # Discard any incomplete text after TCG guest lag.
my $command = $allowlisted{$ARGV[0]};
for my $char (split //, $command) {
    if ($char =~ /^[A-Z]$/) { key("shift", lc($char)); }
    elsif ($char =~ /^[a-z0-9]$/) { key($char); }
    elsif ($char eq ' ') { key('spc'); }
    elsif ($char eq ':') { key('shift', 'semicolon'); }
    elsif ($char eq '=') { key('equal'); }
    elsif ($char eq '-') { key('minus'); }
    elsif ($char eq '_') { key('shift', 'minus'); }
    elsif ($char eq '.') { key('dot'); }
    elsif ($char eq '/') { key('slash'); }
    else { die "Unapproved key request\n"; }
}
key('ret');
alarm 0;
print "Sent allowlisted $ARGV[0] action to disposable guest; verify screenshot.\n";
