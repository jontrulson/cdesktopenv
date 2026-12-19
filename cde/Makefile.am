docsdir = $(CDE_INSTALLATION_TOP)
docs_DATA = CONTRIBUTORS COPYING copyright HISTORY README.md

MAINTAINERCLEANFILES = Makefile.in \
		configure libtool \
		config.guess \
		config.sub \
		config.log \
		config.h.in \
		install-sh

SUBDIRS = lib programs include

# Distribute the source tree once. Recursive distdir targets build
# locale-specific output and omit files read by custom build rules.
# Keep the full recursion for distclean and maintainer-clean.
distdir%: DIST_SUBDIRS =
EXTRA_DIST = util/check-fhs.sh depcomp ylwrap include/cde_config.h.in

dist-hook:
	$(PERL) "$(srcdir)/util/dist-source.pl" "$(srcdir)" "$(distdir)"

.PHONY: install-terminfo
install-terminfo:
	$(MAKE) -C programs/dtterm install-terminfo

if BUILD_DOCS
SUBDIRS += doc
endif
