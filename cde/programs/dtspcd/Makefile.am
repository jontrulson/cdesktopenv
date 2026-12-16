MAITAINERCLEANFILES = Makefile.in

bin_PROGRAMS = dtspcd

dtspcd_CFLAGS = -DCDE_CONFIGURATION_TOP=\"$(CDE_CONFIGURATION_TOP)\" \
		-DCDE_INSTALLATION_TOP=\"$(CDE_INSTALLATION_TOP)\" \
		-DCDE_DATA_TOP=\"$(CDE_DATA_TOP)\" \
		$(DT_INCDIR)

dtspcd_LDADD = $(DTCLIENTLIBS) $(XTOOLLIB)

if SOLARIS
dtspcd_LDADD += -lgen
endif

cfgdir = $(CDE_DATA_TOP)/config
nodist_cfg_DATA = dtspcdenv

# I really think we should get rid of dtspcd in general...

dtspcd_SOURCES = main.c spcd_event.c
