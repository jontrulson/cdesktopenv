#!/usr/bin/perl
# Assemble the CDE sources alongside Automake's bootstrap files.
use strict;
use warnings;
use File::Basename qw(dirname);
use File::Copy qw(copy);
use File::Path qw(make_path);
use File::Spec;

my ($src, $dist) = map { File::Spec->rel2abs($_) } @ARGV;
chdir $src or die "chdir $src: $!\n";
my $manifest = 'CDE-DISTFILES';
my @files;
if (-f $manifest) {
    # A release tarball can be redistributed without Git.
    open my $in, '<', $manifest or die "$manifest: $!\n";
    chomp(@files = <$in>);
    close $in or die "$manifest: $!\n";
} else {
    open my $git, '-|', 'git', 'ls-files', '-z', '--', '.'
        or die "git ls-files: $!\n";
    local $/ = "\0";
    chomp(@files = <$git>);
    close $git or die "make dist requires a Git checkout or $manifest\n";
}

my %listed = map { $_ => 1 } @files;
for my $required (qw(configure.ac Makefile.am util/dist-source.pl
                     programs/dtksh/ksh93/bin/package)) {
    die "Incomplete distribution list: missing $required\n" unless $listed{$required};
}

sub ship {
    my ($path) = @_;
    die "Invalid path: $path\n" if $path =~ m{(^/|(?:^|/)\.\.(?:/|$)|[\r\n])};
    die "Expected a regular source file: $path\n" if -l $path || !-f $path;
    my $dest = "$dist/$path";
    return if -f $dest;  # Already copied by Automake.
    my $dir = dirname($dest);
    make_path($dir) unless -d $dir;
    my @st = stat $path or die "stat $path: $!\n";
    copy($path, $dest) or die "copy $path: $!\n";
    chmod($st[2] & 0777, $dest) or die "chmod $dest: $!\n";
    utime($st[8], $st[9], $dest) or die "utime $dest: $!\n";
}

open my $out, '>', "$dist/$manifest" or die "$dist/$manifest: $!\n";
for my $path (@files) {
    ship($path);
    print {$out} "$path\n" or die "write $manifest: $!\n";
    # Some historical Makefile.am files are outside the configured build.
    if ($path =~ m{(?:^|/)Makefile\.am$}) {
        my $template = dirname($path) . "/Makefile.in";
        ship($template) if -f $template;
    }
}
close $out or die "close $manifest: $!\n";
