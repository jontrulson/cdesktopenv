/*
 * CDE - Common Desktop Environment
 *
 * Copyright (c) 1993-2012, The Open Group. All rights reserved.
 *
 * These libraries and programs are free software; you can
 * redistribute them and/or modify them under the terms of the GNU
 * Lesser General Public License as published by the Free Software
 * Foundation; either version 2 of the License, or (at your option)
 * any later version.
 *
 * These libraries and programs are distributed in the hope that
 * they will be useful, but WITHOUT ANY WARRANTY; without even the
 * implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR
 * PURPOSE. See the GNU Lesser General Public License for more
 * details.
 *
 * You should have received a copy of the GNU Lesser General Public
 * License along with these libraries and programs; if not, write
 * to the Free Software Foundation, Inc., 51 Franklin Street, Fifth
 * Floor, Boston, MA 02110-1301 USA
 */
/*
 *   COMPONENT_NAME: austext
 *
 *   FUNCTIONS: swab_dbrec
 *              swab_objrec
 *
 *   ORIGINS: 27
 *
 *   (C) COPYRIGHT International Business Machines Corp. 1996
 *   All Rights Reserved
 *   Licensed Materials - Property of IBM
 *   US Government Users Restricted Rights - Use, duplication or
 *   disclosure restricted by GSA ADP Schedule Contract with IBM Corp.
 */
/********************* DTSRSWAB.C **********************************
 * $XConsortium: dtsrswab.c /main/2 1996/10/28 13:58:11 drk $
 * July 1996.
 * These functions byte swap and other manipulations on
 * DtSearch or_...  structures to ensure that database records
 * are maintained in a canonical format no matter what machine
 * they are used on.
 * The functions use the standard htonl, htons, ntohl, and ntohs
 * network conversion functions for byte order neutrality.
 * They use the DtSrINT16 and DtSrINT32 typedefs in Search.h
 * to control integer size.
 * The external database records are in the canonical,
 * big-endian "network" order.
 * So that they can be defined as "null" macros on big endian machines,
 * the functions (1) always byte swap in place and  (2) always succeed.
 *
 * $Log$
 */
#include <cde_config.h>
#include <Dt/SearchP.h>

/********************************/
/*				*/
/*	    swab_objrec		*/
/*				*/
/********************************/
void	swab_objrec (struct or_objrec *rec,  SWABDIR direction)
{
#if defined(WORDS_BIGENDIAN)
    return;
#else
    if (direction == NTOH) {
	rec->or_objflags = ntohl(rec->or_objflags);
	rec->or_objuflags = ntohl(rec->or_objuflags);
	rec->or_objsize = ntohl(rec->or_objsize);
	rec->or_objdate = ntohl(rec->or_objdate);
	rec->or_objsecmask = ntohl(rec->or_objsecmask);

	rec->or_objaccess = ntohs(rec->or_objaccess);
	rec->or_objtype = ntohs(rec->or_objtype);
	rec->or_objcost = ntohs(rec->or_objcost);
	rec->or_objhdroffset = ntohs(rec->or_objhdroffset);
	rec->or_objeureka = ntohs(rec->or_objeureka);
    }
    else {	/* going the other direction */
	rec->or_objflags = htonl(rec->or_objflags);
	rec->or_objuflags = htonl(rec->or_objuflags);
	rec->or_objsize = htonl(rec->or_objsize);
	rec->or_objdate = htonl(rec->or_objdate);
	rec->or_objsecmask = htonl(rec->or_objsecmask);

	rec->or_objaccess = htons(rec->or_objaccess);
	rec->or_objtype = htons(rec->or_objtype);
	rec->or_objcost = htons(rec->or_objcost);
	rec->or_objhdroffset = htons(rec->or_objhdroffset);
	rec->or_objeureka = htons(rec->or_objeureka);
    }
    return;
#endif /* WORDS_BIGENDIAN */
}  /* swab_objrec() */


/********************************/
/*				*/
/*	    swab_dbrec		*/
/*				*/
/********************************/
void	swab_dbrec (struct or_dbrec *rec,  SWABDIR direction)
{
#if defined(WORDS_BIGENDIAN)
    return;
#else
    if (direction == NTOH) {
	rec->or_dbflags = ntohl(rec->or_dbflags);
	rec->or_dbuflags = ntohl(rec->or_dbuflags);
	rec->or_reccount = ntohl(rec->or_reccount);
	rec->or_maxdba = ntohl(rec->or_maxdba);
	rec->or_availd99 = ntohl(rec->or_availd99);
	rec->or_unavaild99 = ntohl(rec->or_unavaild99);
	rec->or_hufid = ntohl(rec->or_hufid);
	rec->or_dbsecmask = ntohl(rec->or_dbsecmask);

	rec->or_dbotype = ntohs(rec->or_dbotype);
	rec->or_compflags = ntohs(rec->or_compflags);
	rec->or_dbaccess = ntohs(rec->or_dbaccess);
	rec->or_minwordsz = ntohs(rec->or_minwordsz);
	rec->or_maxwordsz = ntohs(rec->or_maxwordsz);
	rec->or_recslots = ntohs(rec->or_recslots);
	rec->or_fzkeysz = ntohs(rec->or_fzkeysz);
	rec->or_abstrsz = ntohs(rec->or_abstrsz);
	rec->or_language = ntohs(rec->or_language);
    }

    else {	/* going the other direction */
	rec->or_dbflags = htonl(rec->or_dbflags);
	rec->or_dbuflags = htonl(rec->or_dbuflags);
	rec->or_reccount = htonl(rec->or_reccount);
	rec->or_maxdba = htonl(rec->or_maxdba);
	rec->or_availd99 = htonl(rec->or_availd99);
	rec->or_unavaild99 = htonl(rec->or_unavaild99);
	rec->or_hufid = htonl(rec->or_hufid);
	rec->or_dbsecmask = htonl(rec->or_dbsecmask);

	rec->or_dbotype = htons(rec->or_dbotype);
	rec->or_compflags = htons(rec->or_compflags);
	rec->or_dbaccess = htons(rec->or_dbaccess);
	rec->or_minwordsz = htons(rec->or_minwordsz);
	rec->or_maxwordsz = htons(rec->or_maxwordsz);
	rec->or_recslots = htons(rec->or_recslots);
	rec->or_fzkeysz = htons(rec->or_fzkeysz);
	rec->or_abstrsz = htons(rec->or_abstrsz);
	rec->or_language = htons(rec->or_language);
    }
    return;
#endif /* WORDS_BIGENDIAN */
}  /* swab_dbrec() */

/********************* DTSRSWAB.C **********************************/
