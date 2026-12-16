MAINTAINERCLEANFILES = Makefile.in

bin_PROGRAMS = dtterm

dtterm_LDADD = $(LIBTERM) $(DTCLIENTLIBS) $(XTOOLLIB) 

if BSD
dtterm_LDADD += -lutil
endif

if HAS_UTEMPTER_LIBRARY
dtterm_LDADD += -lutempter
endif

dtterm_CFLAGS = -I$(top_builddir)/lib/DtTerm/TermPrim	\
	-I$(top_builddir)/lib/DtTerm/Term			\
	-I$(top_builddir)/lib/DtTerm/TermView	\
	$(DT_INCDIR) \
	-DSUN_TERMINAL_SERVER

dtterm_SOURCES = DtTermLogit.c DtTermMain.c	\
		 sunDtTermServer.c DtTermSyntax.c DtTermLogit.h		\
		 DtTermMain.h DtTermServer.h DtTermSyntax.h

nodist_dtterm_SOURCES = DtTermFallBackResources.c
BUILT_SOURCES = dtterm.ti DtTermFallBackResources.c Dtterm.ad
CLEANFILES = $(BUILT_SOURCES)

cfgdir = $(CDE_DATA_TOP)/config
nodist_cfg_DATA = dtterm.ti
EXTRA_DIST = terminfoChecklist terminfoCreate install-terminfo.sh mkfallbk \
	Dtterm.common Dtterm.fonts Dtterm.hpvue

# The compiled fallback omits the localized user font menu. Retain the
# historical HP VUE resources separately for reference.
Dtterm.ad: Dtterm.common Dtterm.fonts
	cat $^ > $@

DtTermFallBackResources.c: Dtterm.common mkfallbk
	$(SHELL) "$(srcdir)/mkfallbk" < "$<" > "$@"

dtterm.ti: terminfoChecklist terminfoCreate
	$(SHELL) "$(srcdir)/terminfoCreate" < "$<" > "$@"

.PHONY: install-terminfo
install-terminfo: dtterm.ti
	$(SHELL) "$(srcdir)/install-terminfo.sh" "$(TIC)" "$(DESTDIR)" "$(TERMINFO)" "$<"

install-exec-hook:
if INSTALL_DTTERM_SETUID
if REQUIRE_DTTERM_SETUID
	chown root "$(DESTDIR)$(bindir)/dtterm"
	chmod 4755 "$(DESTDIR)$(bindir)/dtterm"
else
	-chown root "$(DESTDIR)$(bindir)/dtterm" && chmod 4755 "$(DESTDIR)$(bindir)/dtterm"
endif
else
	chmod 0755 "$(DESTDIR)$(bindir)/dtterm"
endif
