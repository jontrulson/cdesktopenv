MAINTAINERCLEANFILES = Makefile.in

if HAS_PAM_LIBRARY
nodist_pam_DATA = dtlogin
pamdir = $(PAM_CONFDIR)
endif

configsdir = $(CDE_DATA_TOP)/config
nodist_configs_DATA = Xaccess Xconfig Xservers
nodist_configs_SCRIPTS = sys.dtprofile Xfailsafe Xreset Xsetup Xstartup
xsessdir = $(CDE_DATA_TOP)/config/Xsession.d
nodist_xsess_SCRIPTS = 0060.dtsysenv
nodist_bin_SCRIPTS = Xsession

# Some variants are installed by the localization directories.
login_files = Xservers Xsession Xsetup Xfailsafe Xstartup Xreset
BUILT_SOURCES = $(login_files) sys.dtprofile Xservers.con Xservers.nc \
	Xsession.ive Xconfig.con Xconfig.nc Xresources Xresources.ive
CLEANFILES = $(BUILT_SOURCES) $(login_files:%=%.tmp) $(login_files:%=%.out)

sys.dtprofile: dtprofile
	$(RM) $@
	$(LN_S) $< $@

XBINDIR =
SESSREG = $(if $(XBINDIR),$(XBINDIR)/sessreg,@SESSREG@)
escape_path = $(subst |,\|,$(subst &,\&,$(1)))

# Keep each script self-contained. Resolve X11 paths after configuration
# so the installer can still choose XBINDIR or SESSREG at make time.
Xsession Xsetup: _common.ksh
$(login_files): %: %.pre Makefile
	$(SED) -e '/^# Include common login setup$$/r _common.ksh' \
		-e '/^# Include common login setup$$/d' $< > $@.tmp
	$(SED) -e 's|X11_PREFIX/|$(call escape_path,$(XBINDIR:%=%/))|g' \
		-e 's|X11_CLIENT_DIR|$(call escape_path,$(or $(XBINDIR),$(CDE_X11_DIR)))|g' \
		-e 's|X11_SETUP_DIR|$(call escape_path,$(or $(XBINDIR),$(CDE_X11_SETUP_DIR)))|g' \
		-e 's|CDE_SESSREG|$(call escape_path,$(SESSREG))|g' $@.tmp > $@.out
	mv -f $@.out $@
	$(RM) $@.tmp

Xservers.con Xservers.nc: Xservers
	cp $< $@
Xconfig.con Xconfig.nc: Xconfig
	cp $< $@
Xsession.ive: Xsession
	cp $< $@

if SOLARIS
language_resources = Xresources.sun
else
if AIX4
language_resources = Xresources.aix4
else
if AIX
language_resources = Xresources.aix
else
language_resources =
endif
endif
endif

Xresources: Xresources.pre $(language_resources)
	cat $^ > $@

Xresources.ive: Xresources
	$(SED) -e 's/^!! \(Dtlogin\*highlightColor:\).*/   \1 #7D7DCBCBD4D4/' \
		-e 's/^!! \(Dtlogin\*logo\*Background:\).*/   \1 #7D7DCBCBD4D4/' \
		-e 's/^.*Dtlogin\*logo\*bitmapFile:.*/   Dtlogin*logo*bitmapFile: MPowerLogo/' \
		$< > $@

# Parse the configured scripts without starting a display or updating utmp.
check-local: $(login_files)
	$(SHELL) -n Xfailsafe
	@for f in Xsession Xsetup Xstartup Xreset 0060.dtsysenv dtlslocale dtprofile; do \
		$(KSH) -n "$$f" || exit 1; \
	done
	@for f in Xsession Xsetup; do \
		grep -q 'fontpath=' "$$f" || exit 1; \
	done
	@if grep -E 'X11_(CLIENT_DIR|SETUP_DIR|PREFIX)|CDE_SESSREG' $(login_files); then \
		echo "Unresolved login command" >&2; exit 1; \
	fi
