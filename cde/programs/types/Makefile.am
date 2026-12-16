MAINTAINERCLEANFILES = Makefile.in

# config.status generates the action files consumed by localization.
EXTRA_DIST = mail-append.inc

# Only AIX and Solaris provide these extra X clients. Keep inactive
# message references out of the input to the localization tool.
if AIX
x11_actions = unsupported-x11
else
if SOLARIS
x11_actions = unsupported-x11
else
x11_actions =
endif
endif

BUILT_SOURCES = unsupported.dt
CLEANFILES = $(BUILT_SOURCES)

unsupported.dt: unsupported.pre $(x11_actions)
	cat $^ > $@

# AC_SUBST_FILE reads this fragment when config.status generates dtmail.dt.
dtmail.dt: $(srcdir)/mail-append.inc

check-local:
	@if grep -E 'CDE_(INSTALLATION_TOP|DATA_TOP|CONFIGURATION_TOP|LOGFILES_TOP)|COMMENT_STAR' \
		*.dt dtwm.fp dt.softinit error.ds; then \
		echo "Unresolved desktop action" >&2; exit 1; \
	fi
	@grep -F 'MailAppend "%(File)Arg_1%" "%(File)Arg_2%" $(bindir)' dtmail.dt >/dev/null
	@grep -F 'MailAppendRm "%(File)Arg_1%" "%(File)Arg_2%" $(bindir)' dtmail.dt >/dev/null
