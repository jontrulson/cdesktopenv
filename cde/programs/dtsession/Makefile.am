MAINTAINERCLEANFILES = Makefile.in

bin_PROGRAMS = dtsession

nodist_bin_SCRIPTS = dtsession_res

if HAS_PAM_LIBRARY
DTPAMSVCLIB = $(LIBPAMSVC)
else
DTPAMSVCLIB =
endif

dtsession_CFLAGS = -DCDE_INSTALLATION_TOP=\"$(CDE_INSTALLATION_TOP)\" \
-DCDE_DATA_TOP=\"$(CDE_DATA_TOP)\" \
          -DCDE_CONFIGURATION_TOP=\"$(CDE_CONFIGURATION_TOP)\" \
	  -Ddtsession

dtsession_SOURCES = SmMain.c SmHelp.c SmGlobals.c SmCommun.c		\
	SmError.c SmProperty.c SmProtocol.c SmSave.c SmScreen.c		\
	SmRestore.c SmUI.c SmWindow.c SmLock.c SrvPalette.c		\
	SrvFile_io.c SmStrDefs.c SmConMgmt.c SmXSMP.c SmAuth.c		\
	SmWatch.c SmProp.c SmDB.c OWsync.h SmGlobals.h SmProperty.h	\
	SmScreen.h SmXSMP.h SmAuth.h Sm.h SmProp.h SmUI.h		\
	SrvFile_io.h SmCommun.h SmHelp.h SmProtocol.h SmWatch.h Srv.h	\
	SmConMgmt.h SmHftRing.h SmResource.h SmWindow.h SrvPalette.h	\
	SmDB.h SmLock.h SmRestore.h SmXdef.h SmError.h			\
	SmMigResources.h SmSave.h SmXrm.h


dtsession_LDADD = $(DTCLIENTLIBS) $(XTOOLLIB) $(DTPAMSVCLIB)

if SOLARIS
dtsession_SOURCES += OWsync.c
dtsession_LDADD += -lelf
endif

if LINUX
dtsession_CFLAGS += -DUSE_X11SSEXT
dtsession_LDADD += $(TIRPCLIB) -lXss
endif

if BSD
dtsession_CFLAGS += -DUSE_X11SSEXT
dtsession_LDADD +=  -lXss
endif

# Honor the same X11 client directory as dtlogin and dtimsstart.
XRDB = $(if $(XBINDIR),$(XBINDIR)/xrdb,@XRDB@)

SUBDIRS = config

BUILT_SOURCES = dtloadresources sys.session sys.session.ive
CLEANFILES = $(BUILT_SOURCES) dtsession_res dtloadresources.out

dtsession_res: dtloadresources
	$(RM) $@
	$(LN_S) $< $@

# Keep the make-time XBINDIR override for installed X11 trees.
xrdb_replacement = $(subst |,\|,$(subst &,\&,$(XRDB)))

dtloadresources: dtloadresources.pre Makefile
	$(SED) -e 's|CDE_XRDB_PROGRAM|$(xrdb_replacement)|g' $< > $@.out
	chmod 755 $@.out
	mv $@.out $@

# The IVE session opens the home directory via an action.
sys.session: sys.session.pre
	$(SED) 's|DTSM_FILE_MANAGER|dtfile -dir ~ -geometry +700+0|' $< > $@

sys.session.ive: sys.session.pre
	$(SED) 's|DTSM_FILE_MANAGER|dtaction OpenHomeDir|' $< > $@

if INSTALL_DTSESSION_SETUID
install-exec-hook:
if REQUIRE_DTSESSION_SETUID
	chown root "$(DESTDIR)$(bindir)/dtsession" && \
	    chmod 4755 "$(DESTDIR)$(bindir)/dtsession"
else
	-chown root "$(DESTDIR)$(bindir)/dtsession" && \
	    chmod 4755 "$(DESTDIR)$(bindir)/dtsession"
endif
endif
