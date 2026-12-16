xsessiondir = $(CDE_DATA_TOP)/config/Xsession.d

MAINTAINERCLEANFILES = Makefile.in

bin_PROGRAMS = dtimsstart

# Honor the existing make-time X11 directory override.
XRDB = $(if $(XBINDIR),$(XBINDIR)/xrdb,@XRDB@)

nodist_xsession_SCRIPTS = 0020.dtims

dtimsstart_CFLAGS = -DNLS -DXRDB_PATH=\"$(XRDB)\" \
    -DCDE_INSTALLATION_TOP=\"$(CDE_INSTALLATION_TOP)\" \
    -DCDE_DATA_TOP=\"$(CDE_DATA_TOP)\" \
    -DCDE_CONFIGURATION_TOP=\"$(CDE_CONFIGURATION_TOP)\" \
    -DCDE_LOGFILES_TOP=\"$(CDE_LOGFILES_TOP)\"

dtimsstart_LDADD = $(DTCLIENTLIBS) $(XTOOLLIB)

dtimsstart_SOURCES = action.c env.c file.c main.c remote.c select.c	\
		     start.c util.c win.c ximserr.h ximsfunc.h xims.h	\
		     ximspath.h

imsdir = $(CDE_DATA_TOP)/config/ims
dist_ims_DATA = conf/start.conf
