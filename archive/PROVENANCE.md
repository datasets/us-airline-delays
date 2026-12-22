# Provenance

Retrieved 22 December 2026. The zip is 17 MB, so it is not committed; it stays on the builder's disk, and `RAW_ZIP=archive/ot_delaycause.zip python3 scripts/build.py` builds from it. It holds Airline_Delay_Cause.csv (74 MB) and Download_Column_Definitions.xlsx.

| File | URL | sha256 |
|---|---|---|
| ot_delaycause.zip | https://www.transtats.bts.gov/OT_Delay/ot_delaycause1_DL.aspx?8n4=9ur4r%20Brn4z106u%20or69rr0%20FHDHF%20NaQ%20FHGFF | 2fc07eee667760b7f6a49a9fae32267df689ecc881ca580fa59ad2ed908a5251 |

The two codes in the URL are the first and last month: year x 12 + month, with digits written as letters D=0 to M=9 (FHDHF = 24042 = June 2003, FHGFF = 24322 = October 2026). The build asks for the current month as the end; the server then returns everything available. The zip is generated on request, so its sha256 changes with each download.

Licence: the download page states no terms. The Bureau of Transportation Statistics is a US federal agency; its works are not subject to copyright in the US (17 U.S.C. 105, https://www.law.cornell.edu/uscode/text/17/105).

Who reports, from https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD&Yv0x=D: "certified U.S. air carriers that account for at least half of one percent of domestic scheduled passenger revenues. In 2018 the percent changed from one percent to half of one percent." The download page adds: "The numbers are for the marketing, reporting operating, and codeshare carriers from January 2018."
