        EXEC_STRING     sh -c ' \
        mailbox=\$1; src=\$2; bindir=\$3; \
        if [ "\$mailbox" -ef "\$src" ] || \
           ! LC_ALL=C "\$bindir/dttypes" -type "\$src" | grep -q " is of type DTMAIL_FILE\$"; then \
            error="\$4"; \
        elif error=\$(cat "\$src" 2>&1 >>"\$mailbox"); then \
            [ "\$0" = MailAppendRm ] || exit 0; \
            error=\$(rm "\$src" 2>&1) && exit 0; \
        fi; \
        "\$bindir/dterror.ds" "\$error" "\$5" "\$6"' \
