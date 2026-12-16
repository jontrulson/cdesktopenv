MAINTAINERCLEANFILES = Makefile.in

nodist_bin_SCRIPTS = dtappintegrate

EXTRA_DIST = check-integration.sh

check-local:
	KSH="$(KSH)" $(SHELL) "$(srcdir)/check-integration.sh"
