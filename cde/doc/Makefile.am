MAINTAINERCLEANFILES = Makefile.in

SUBDIRS = en_US.UTF-8

if GERMAN
SUBDIRS += de_DE.UTF-8
endif

if FRENCH
SUBDIRS += fr_FR.UTF-8
endif

if SPANISH
SUBDIRS += es_ES.UTF-8
endif

if ITALIAN
SUBDIRS += it_IT.UTF-8
endif

if JAPANESE
SUBDIRS += ja_JP.UTF-8
endif

# Preserve a real manual directory even when its configured paths use
# different spellings. An existing compatibility symlink can be replaced.
# Prefer a relative link for manuals under the installation prefix; keep
# externally configured manual directories absolute. Do not rewrite paths
# with parent-directory components or an ambiguous prefix boundary.
install-data-hook:
	if test "$(CDE_INSTALLATION_TOP)/man" = "$(mandir)"; then \
		exit 0; \
	fi; \
	compat="$(DESTDIR)$(CDE_INSTALLATION_TOP)/man"; \
	if test -d "$$compat" && test ! -L "$$compat" && \
	    compat_dir=$$(cd -P "$$compat" && pwd -P) && \
	    man_dir=$$(cd -P "$(DESTDIR)$(mandir)" && pwd -P) && \
	    test "$$compat_dir" = "$$man_dir"; then \
		exit 0; \
	fi; \
	target="$(mandir)"; \
	prefix="$(CDE_INSTALLATION_TOP)"; \
	prefix="$${prefix%/}/"; \
	case "$$target" in \
	    "$$prefix"?*) \
		relative="$${target#"$$prefix"}"; \
		case "$$relative" in \
		    /*|..|../*|*/..|*/../*) ;; \
		    -*) target="./$$relative" ;; \
		    *) target="$$relative" ;; \
		esac ;; \
	esac; \
	$(RM) "$$compat" && \
	cd "$(DESTDIR)$(CDE_INSTALLATION_TOP)" && $(LN_S) "$$target" man
