MAINTAINERCLEANFILES = Makefile.in

nodist_bin_SCRIPTS = dtprintegrate dtlp dtlpsetup

check-local:
	grep -F '$(bindir)/dtaction Print %(File)Arg_1%' dtprintegrate
	grep -F '$(bindir)/dtaction Dtqueueinfo' dtprintegrate
