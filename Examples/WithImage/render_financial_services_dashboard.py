import duckdb
import pandas as pd
import json
from pathlib import Path
from datetime import datetime

SQL = r'''WITH tickers AS (SELECT * FROM read_csv_auto('./Datasets/SHARADAR-TICKERS.csv')), prices_raw AS (SELECT * FROM read_csv_auto('./Datasets/prices-2012-2018.csv')), fs_tickers AS (SELECT DISTINCT ticker FROM tickers WHERE sector = 'Financial Services' AND ticker IS NOT NULL), daily_prices AS (SELECT CAST(date AS DATE) AS date, ticker, price FROM prices_raw UNPIVOT(price FOR ticker IN ("AAME", "AAOI", "AAN", "AAON", "AAPL", "AAT", "AAWW", "AAXN", "ABAX", "ABCB", "ABEO", "ABG", "ABM", "ABMD", "ABR", "ABT", "ABTX", "ACAD", "ACBI", "ACC", "ACCO", "ACET", "ACFC", "ACGL", "ACHC", "ACHN", "ACIA", "ACIW", "ACLS", "ACM", "ACNB", "ACOR", "ACRE", "ACRS", "ACRX", "ACTG", "ACU", "ACXM", "ADBE", "ADC", "ADES", "ADI", "ADM", "ADMA", "ADMP", "ADMS", "ADP", "ADRO", "ADS", "ADSK", "AEE", "AEGN", "AEHR", "AEIS", "AEL", "AEM", "AEO", "AEP", "AER", "AERI", "AES", "AEY", "AFG", "AFH", "AFHBL", "AFI", "AFMD", "AFSI", "AG", "AGCO", "AGEN", "AGFS", "AGIO", "AGLE", "AGM", "AGM.A", "AGM.B", "AGM.C", "AGM.A", "AGM.D", "AGO", "AGRO", "AGRX", "AGX", "AGYS", "AHC", "AHGP", "AHH", "AHL", "AHL.B", "AHL.C", "AHL.D", "AHS", "AHT", "AHT.D", "AHT.F", "AHT.G", "AHT.H", "AHT.I", "AI", "AIMC", "AIN", "AINC", "AINV", "AIR", "AIRG", "AIT", "AIV", "AIZ", "AJG", "AKAM", "AKBA", "AKR", "AKRX", "AL", "ALB", "ALE", "ALEX", "ALG", "ALGN", "ALGT", "ALIM", "ALJ", "ALK", "ALL", "ALLE", "ALLT", "ALLY", "ALNY", "ALOG", "ALOT", "ALR", "ALRM", "ALSK", "ALSN", "ALT", "ALTR", "ALV", "ALX", "AMAG", "AMAT", "AMBA", "AMBC", "AMBCW", "AMC", "AME", "AMED", "AMG", "AMGN", "AMKR", "AMNB", "AMOT", "AMOV", "AMP", "AMPE", "AMPH", "AMRB", "AMRC", "AMRI", "AMRK", "AMRN", "AMRS", "AMSF", "AMSG", "AMSF", "AMT", "AMTD", "AMTX", "AMWD", "AMZN", "AN", "ANAB", "ANAT", "ANCX", "ANDA", "ANDAR", "ANDAU", "ANDAW", "ANDE", "ANET", "ANF", "ANGO", "ANIK", "ANIP", "ANSS", "ANTM", "AON", "AOS", "AOSL", "AP", "APA", "APAM", "APC", "APD", "APDN", "APEI", "APEN", "APH", "APLE", "APLP", "APOG", "APPF", "APPN", "APPS", "APRI", "APTI", "APTO", "APTS", "APTV", "APVO", "APWC", "AQB", "AQMS", "AQN", "AQUA", "AR", "ARA", "ARAY", "ARC", "ARCB", "ARCC", "ARCI", "ARCW", "ARD", "ARDC", "ARDM", "ARDX", "ARE", "ARES", "ARGD", "ARGO", "ARGS", "ARH.C", "ARI", "ARII", "ARKR", "ARL", "ARLP", "ARMK", "ARNA", "ARNC", "AROC", "AROW", "ARQL", "ARR", "ARRS", "ARRY", "ARTNA", "ARTW", "ARW", "ASCMA", "ASCMB", "ASEI", "ASFI", "ASG", "ASGN", "ASH", "ASIX", "ASLN", "ASMB", "ASNA", "ASPN", "ASPS", "ASPU", "ASR", "ASTE", "ASUR", "ASV", "ASX", "ATAX", "ATEC", "ATEN", "ATGE", "ATHM", "ATHN", "ATHX", "ATI", "ATKR", "ATLC", "ATLO", "ATNI", "ATNX", "ATO", "ATOM", "ATOS", "ATR", "ATRA", "ATRC", "ATRI", "ATRO", "ATRS", "ATSG", "ATTO", "ATU", "ATVI", "ATXI", "AU", "AUBN", "AUDC", "AUMN", "AUPH", "AUTO", "AUY", "AVA", "AVAL", "AVAV", "AVB", "AVD", "AVDL", "AVEO", "AVGO", "AVGR", "AVHI", "AVID", "AVIR", "AVK", "AVNS", "AVNW", "AVP", "AVT", "AVX", "AVXL", "AVY", "AWI", "AWK", "AWRE", "AXAS", "AXDX", "AXE", "AXGN", "AXL", "AXP", "AXR", "AXS", "AXSM", "AXTA", "AXTI", "AYI", "AYR", "AYTU", "AZN", "AZO", "AZPN", "AZZ", "B", "BA", "BABY", "BAC", "BANC", "BANC.C", "BANF", "BANFP", "BANR", "BANX", "BAS", "BASI", "BATRA", "BATRK", "BAX", "BBBY", "BBCN", "BBGI", "BBN", "BBOX", "BBRC", "BBT", "BBVA", "BBW", "BBY", "BC", "BCBP", "BCC", "BCDA", "BCEI", "BCEIW", "BCLI", "BCO", "BCOM", "BCOR", "BCOV", "BCPC", "BCR", "BCRX", "BCS", "BCSF", "BCX", "BDC", "BDCZ", "BDCZZ", "BDE", "BDGE", "BDJ", "BDL", "BDN", "BDSI", "BDX", "BEAT", "BECN", "BEL", "BEP", "BERY", "BF.A", "BF.B", "BFC", "BFI", "BFIN", "BFK", "BFO", "BFS", "BFY", "BFZ", "BG", "BGB", "BGCP", "BGFV", "BGG", "BGH", "BGIO", "BGNE", "BGR", "BGS", "BGSF", "BGT", "BGX", "BGY", "BH", "BHB", "BHE", "BHF", "BHP", "BHV", "BIB", "BICK", "BID", "BIDU", "BIIB", "BIO", "BIO.B", "BIOC", "BIOL", "BIOP", "BIP", "BIT", "BJRI", "BK", "BKCC", "BKD", "BKE", "BKEP", "BKEPP", "BKH", "BKI", "BKJ", "BKK", "BKN", "BKS", "BKT", "BKTI", "BKU", "BKYI", "BL", "BLBD", "BLCM", "BLD", "BLDP", "BLDR", "BLE", "BLFS", "BLIN", "BLJ", "BLKB", "BLMN", "BLMT", "BLNK", "BLPH", "BLRX", "BLUE", "BLVD", "BLW", "BLX", "BMA", "BME", "BMI", "BMO", "BMRA", "BMRC", "BMRN", "BMS", "BMTC", "BMY", "BNCL", "BNCN", "BNED", "BNFT", "BNS", "BNSO", "BNTC", "BNTCW", "BOCH", "BOE", "BOFI", "BOH", "BOJA", "BOKF", "BOLD", "BOMN", "BOOM", "BOOT", "BORN", "BOSC", "BOTJ", "BOX", "BOXL", "BP", "BPFH", "BPFHP", "BPFHW", "BPI", "BPK", "BPL", "BPMC", "BPOP", "BPOPM", "BPOPN", "BPRN", "BPT", "BPTH", "BPY", "BQH", "BR", "BRCD", "BRC", "BREW", "BRFS", "BRG", "BRID", "BRK.A", "BRK.B", "BRKL", "BRKR", "BRKS", "BRO", "BRT", "BRX", "BSAC", "BSBR", "BSD", "BSE", "BSET", "BSI", "BSL", "BSM", "BSMX", "BSQR", "BSRR", "BST", "BSTC", "BTA", "BTE", "BTEC", "BTECU", "BTECW", "BTG", "BTI", "BTN", "BTO", "BTT", "BTU", "BTZ", "BURL", "BV", "BWA", "BWFG", "BWINA", "BWINB", "BWLD", "BWP", "BWXT", "BX", "BXC", "BXG", "BXMT", "BXS", "BY", "BYD", "BYFC", "BZH", "BZUN", "C", "CA", "CAA", "CAAS", "CABO", "CAC", "CACC", "CACG", "CACI", "CADE", "CAE", "CAF", "CAG", "CAH", "CAJ", "CAKE", "CAL", "CALA", "CALD", "CALM", "CALX", "CAMP", "CAMT", "CANF", "CAPL", "CAPR", "CAR", "CARA", "CARB", "CASA", "CASH", "CASI", "CASM", "CASS", "CASY", "CAT", "CATB", "CATM", "CATO", "CATY", "CAVM", "CB", "CBA", "CBB", "CBB.B", "CBD", "CBFV", "CBI", "CBK", "CBL", "CBL.D", "CBL.E", "CBM", "CBMG", "CBMX", "CBNJ", "CBPO", "CBRE", "CBRL", "CBS", "CBS.A", "CBT", "CBTX", "CBU", "CBX", "CBZ", "CC", "CCBG", "CCC", "CCE", "CCF", "CCI", "CCIH", "CCJ", "CCK", "CCLP", "CCMP", "CCNE", "CCNI", "CCO", "CCOI", "CCR", "CCRN", "CCS", "CCU", "CCXI", "CCZ", "CDE", "CDEV", "CDK", "CDLX", "CDMO", "CDNA", "CDNS", "CDOR", "CDR", "CDR.B", "CDR.C", "CDTI", "CDTX", "CDW", "CDXC", "CDXS", "CDZI", "CE", "CEA", "CECE", "CELG", "CELH", "CELP", "CEM", "CEMP", "CEN", "CENT", "CENTA", "CENX", "CEO", "CEQP", "CERC", "CERN", "CERS", "CET", "CETV", "CETX", "CETXP", "CETXW", "CEVA", "CF", "CFA", "CFBI", "CFBK", "CFCO", "CFFI", "CFFN", "CFG", "CFMS", "CFR", "CFRX", "CFRXW", "CFRA", "CFX", "CG", "CGA", "CGEN", "CGG", "CGIX", "CGNT", "CGNX", "CGO", "CHA", "CHCI", "CHCO", "CHCT", "CHD", "CHDN", "CHE", "CHEF", "CHEK", "CHEKW", "CHFC", "CHFN", "CHFS", "CHGG", "CHH", "CHK", "CHK.D", "CHKE", "CHKP", "CHL", "CHMA", "CHMG", "CHMI", "CHMI.A", "CHN", "CHNR", "CHRA", "CHRS", "CHRW", "CHS", "CHSCL", "CHSCM", "CHSCN", "CHSCO", "CHSCP", "CHT", "CHTR", "CHU", "CHUY", "CHW", "CHY", "CI", "CIA", "CIB", "CIE", "CIEN", "CIF", "CIG", "CIG.C", "CII", "CIK", "CIM", "CINF", "CINR", "CIO", "CIR", "CISN", "CIT", "CIVB", "CIVBP", "CIX", "CJJD", "CKH", "CKX", "CL", "CLB", "CLBK", "CLBS", "CLCT", "CLD", "CLDC", "CLDR", "CLDX", "CLF", "CLFD", "CLGX", "CLH", "CLI", "CLIR", "CLLS", "CLMT", "CLNE", "CLNS", "CLPR", "CLRB", "CLRBZ", "CLRO", "CLSD", "CLSN", "CLW", "CLWT", "CLX", "CM", "CMA", "CMBM", "CMC", "CMCO", "CMCSA", "CMCT", "CMCU", "CMD", "CME", "CMFN", "CMG", "CMI", "CMO", "CMO.E", "CMP", "CMPR", "CMRE", "CMRE.B", "CMRE.C", "CMRE.D", "CMRE.E", "CMRX", "CMS", "CMT", "CMTL", "CMU", "CNA", "CNAT", "CNBKA", "CNC", "CNCE", "CNCR", "CNDT", "CNET", "CNFR", "CNFRL", "CNHI", "CNI", "CNIT", "CNK", "CNMD", "CNNE", "CNO", "CNOB", "CNP", "CNQ", "CNR", "CNS", "CNSL", "CNTF", "CNTY", "CNX", "CNXR", "CNY", "CO", "COBZ", "CODA", "CODI", "CODI.A", "CODI.B", "CODX", "COF", "COG", "COHN", "COHR", "COHU", "COKE", "COL", "COLB", "COLL", "COLM", "COMM", "CONE", "CONN", "COO", "COOP", "COP", "COR", "CORE", "CORI", "CORR", "CORT", "COST", "COTV", "COTY", "COUP", "COWN", "CP", "CPA", "CPAC", "CPAH", "CPB", "CPE", "CPF", "CPG", "CPHC", "CPHI", "CPIX", "CPL", "CPLP", "CPRT", "CPRX", "CPS", "CPSH", "CPST", "CPT", "CR", "CRAY", "CREE", "CREG", "CRESY", "CRH", "CRI", "CRIS", "CRK", "CRL", "CRM", "CRMD", "CRME", "CRMT", "CRNT", "CROX", "CRR", "CRS", "CRSP", "CRT", "CRTO", "CRUS", "CRVL", "CRVS", "CRWS", "CRY", "CS", "CSBR", "CSCO", "CSF", "CSFL", "CSGP", "CSGS", "CSII", "CSIQ", "CSL", "CSOD", "CSPI", "CSQ", "CSS", "CSTE", "CSTR", "CSU", "CSV", "CSWC", "CSWI", "CSX", "CTAA", "CTAS", "CTB", "CTBI", "CTDD", "CTEK", "CTG", "CTHR", "CTIB", "CTIC", "CTL", "CTLT", "CTMX", "CTO", "CTR", "CTRE", "CTRL", "CTRN", "CTS", "CTSH", "CTSO", "CTT", "CTWS", "CTXR", "CTXRW", "CTXS", "CUB", "CUBA", "CUBI", "CUBI.C", "CUBI.D", "CUBI.E", "CUBI.F", "CUBN", "CUBS", "CUDA", "CUK", "CULP", "CUNB", "CURO", "CUTR", "CUZ", "CVBF", "CVCO", "CVCY", "CVE", "CVEO", "CVGI", "CVGW", "CVI", "CVLY", "CVM", "CVNA", "CVRR", "CVS", "CVTI", "CVU", "CVV", "CW", "CWBC", "CWCO", "CWEN", "CWH", "CWST", "CWT", "CX", "CXDC", "CXE", "CXH", "CXO", "CXP", "CXR", "CXSE", "CY", "CYAD", "CYAN", "CYBE", "CYBR", "CYCC", "CYCCP", "CYD", "CYH", "CYHHZ", "CYS", "CYS.A", "CYS.B", "CYTK", "CYTR", "CYTX", "CZNC", "CZR", "CZR.A", "D", "DAC", "DAIO", "DAKT", "DAL", "DAN", "DAR", "DATA", "DATE", "DAVE", "DAX", "DB", "DBD", "DBI", "DBL", "DCI", "DCIX", "DCM", "DCO", "DCOM", "DCT", "DCTH", "DD", "DDR", "DDR.J", "DDR.K", "DDS", "DDT", "DE", "DEA", "DECK", "DEI", "DEL", "DENN", "DEO", "DEX", "DF", "DFBG", "DFFN", "DFIN", "DFP", "DFS", "DG", "DGAS", "DGB", "DGICA", "DGICB", "DGII", "DGLY", "DGX", "DHF", "DHIL", "DHR", "DHT", "DHX", "DIN", "DIOD", "DIS", "DISCA", "DISCB", "DISCK", "DISH", "DIT", "DJCO", "DK", "DKL", "DKS", "DLA", "DLB", "DLHC", "DLNG", "DLNG.A", "DLPN", "DLR", "DLR.C", "DLR.G", "DLR.H", "DLR.I", "DLTH", "DLTR", "DLX", "DMB", "DMF", "DMLP", "DMO", "DNB", "DNBF", "DNN", "DNOW", "DNR", "DO", "DOC", "DOOR", "DORM", "DOV", "DOW", "DOX", "DPG", "DPS", "DPW", "DPZ", "DQ", "DRAD", "DRD", "DRE", "DRH", "DRI", "DRIO", "DRNA", "DRQ", "DRRX", "DS", "DS.B", "DSKE", "DSKEW", "DSL", "DSM", "DSPG", "DST", "DSU", "DSW", "DSWL", "DTE", "DTEC", "DTF", "DTJ", "DTQ", "DTRM", "DTUL", "DTUS", "DTW", "DUK", "DUKH", "DV", "DVA", "DVAX", "DVD", "DVMT", "DVN", "DWDP", "DWSN", "DX", "DX.B", "DXC", "DXCM", "DXLG", "DXPE", "DY", "DYAX", "DYN", "DYNT", "DZSI", "EAB", "EACQ", "EACQU", "EACQW", "EAE", "EARN", "EAT", "EBAY", "EBF", "EBIX", "EBMT", "EBR", "EBR.B", "EBS", "EC", "ECA", "ECC", "ECHO", "ECL", "ECOL", "ECOM", "ECON", "ECPG", "ECR", "ECT", "ED", "EDAP", "EDD", "EDF", "EDI", "EDIT", "EDN", "EDR", "EDU", "EE", "EEA", "EEX", "EFC", "EFF", "EFII", "EFSC", "EFR", "EFT", "EFX", "EGAN", "EGBN", "EGF", "EGHT", "EGIF", "EGLE", "EGO", "EGOV", "EGP", "EGRX", "EGY", "EHC", "EHI", "EHTH", "EIG", "EIGI", "EIGR", "EIX", "EL", "ELA", "ELC", "ELEC", "ELF", "ELGX", "ELJ", "ELLI", "ELMD", "ELS", "ELY", "EMAN", "EMCB", "EMCF", "EMCI", "EMD", "EME", "EMES", "EMKR", "EML", "EMN", "EMO", "EMP", "EMR", "ENB", "ENDP", "ENFC", "ENG", "ENH", "ENIA", "ENIC", "ENJ", "ENLC", "ENLK", "ENO", "ENPH", "ENS", "ENSG", "ENT", "ENTG", "ENTL", "ENTL.WS", "ENV", "ENVA", "ENZ", "EOCW", "EOD", "EOG", "EOI", "EOS", "EOT", "EPAM", "EPAY", "EPC", "EPD", "EPE", "EPHE", "EPIQ", "EPR", "EPR.C", "EPR.E", "EPR.G", "EPRS", "EPSN", "EQT", "EQY", "ERA", "ERIC", "ERIE", "ERII", "ERJ", "ES", "ESBK", "ESCA", "ESE", "ESIO", "ESL", "ESLT", "ESND", "ESNT", "ESPR", "ESQ", "ESS", "ESTE", "ESV", "ETB", "ETE", "ETFC", "ETH", "ETJ", "ETM", "ETN", "ETO", "ETP", "ETR", "ETSY", "ETV", "ETW", "ETX", "ETY", "EURN", "EV", "EVA", "EVBN", "EVC", "EVEP", "EVER", "EVF", "EVFM", "EVG", "EVGN", "EVH", "EVK", "EVLV", "EVM", "EVOK", "EVR", "EVRI", "EVT", "EVTC", "EW", "EWBC", "EXA", "EXAC", "EXAS", "EXC", "EXD", "EXEL", "EXFO", "EXG", "EXK", "EXLS", "EXP", "EXPE", "EXPD", "EXPO", "EXPR", "EXR", "EXTN", "EXTR", "EYEG", "EYEN", "EYES", "EYESW", "EZPW", "F", "FAAR", "FAB", "FACE", "FALC", "FANG", "FARM", "FARO", "FAST", "FATE", "FB", "FBC", "FBHS", "FBIZ", "FBK", "FBM", "FBMS", "FBNC", "FBP", "FBR", "FBSS", "FC", "FCAU", "FCBC", "FCCO", "FCCY", "FCEF", "FCF", "FCFS", "FCN", "FCNCA", "FCPT", "FCS", "FCT", "FCX", "FDBC", "FDC", "FDEF", "FDEU", "FDNI", "FDP", "FDS", "FDUS", "FDX", "FE", "FEIM", "FELE", "FELP", "FEM", "FENG", "FEO", "FET", "FEYE", "FF", "FFA", "FFBC", "FFBW", "FFC", "FFG", "FFIC", "FFIN", "FFIV", "FFKT", "FFNW", "FFWM", "FGB", "FGEN", "FGP", "FHB", "FHN", "FHN.A", "FHY", "FI", "FIBK", "FICO", "FIF", "FIG", "FII", "FIS", "FISI", "FISV", "FIT", "FITB", "FIX", "FL", "FLC", "FLDM", "FLEX", "FLGT", "FLIC", "FLIR", "FLL", "FLN", "FLO", "FLOW", "FLR", "FLS", "FLT", "FLWS", "FLXN", "FLXS", "FLY", "FMAO", "FMB", "FMBH", "FMBI", "FMC", "FMCI", "FMCIU", "FMCIW", "FMK", "FMNB", "FMO", "FMSA", "FMX", "FMY", "FN", "FNB", "FNB.E", "FNCB", "FND", "FNF", "FNGN", "FNHC", "FNJN", "FNK", "FNLC", "FNSR", "FNV", "FNWB", "FOE", "FOF", "FOLD", "FOMX", "FOR", "FORD", "FORM", "FORR", "FORTY", "FOSL", "FOX", "FOXA", "FOXF", "FPF", "FPI", "FPI.B", "FPL", "FR", "FRA", "FRAC", "FRAN", "FRBA", "FRBK", "FRC", "FRC.C", "FRC.D", "FRC.E", "FRC.F", "FRC.G", "FRC.H", "FRED", "FRGI", "FRME", "FRPT", "FRSH", "FSAM", "FSB", "FSB.WS", "FSBW", "FSCT", "FSD", "FSFG", "FSFR", "FSLR", "FSNN", "FSS", "FSTR", "FSV", "FT", "FTA.C", "FTAI", "FTD", "FTEK", "FTFT", "FTHI", "FTHY", "FTI", "FTK", "FTNT", "FTR", "FTS", "FTSI", "FTSM", "FTV", "FUL", "FUN", "FUNC", "FVE", "FWRD", "GAB", "GABC", "GAI", "GAIN", "GAINM", "GAINN", "GALE", "GALT", "GAM", "GARS", "GASS", "GATX", "GBAB", "GBCI", "GBDC", "GBL", "GBLI", "GBT", "GBX", "GCAP", "GCBC", "GCI", "GCO", "GCV", "GD", "GDDY", "GDEN", "GDI", "GDL", "GDL.B", "GDO", "GDOT", "GDS", "GE", "GECC", "GECCM", "GECCN", "GEE", "GEF", "GEF.B", "GEL", "GEN", "GENC", "GEO", "GEOS", "GERN", "GES", "GFN", "GFNCP", "GFNSL", "GFY", "GG", "GGG", "GGM", "GGN", "GGP", "GGT", "GGT.B", "GGZ", "GHC", "GHDX", "GHM", "GHY", "GIFI", "GIGA", "GIGM", "GIII", "GILD", "GIL", "GIS", "GJH", "GJO", "GJP", "GJR", "GJS", "GJT", "GKOS", "GLA", "GLAD", "GLBS", "GLBZ", "GLDD", "GLNG", "GLO", "GLOB", "GLOG", "GLOG.A", "GLP", "GLPG", "GLPI", "GLT", "GLUU", "GLW", "GM", "GME", "GMED", "GMRE", "GMS", "GMTA", "GMTB", "GMTC", "GMZ", "GNC", "GNE", "GNK", "GNL", "GNMK", "GNRC", "GNT", "GNTA", "GNTX", "GNUS", "GOGO", "GOL", "GOLF", "GOOD", "GOODM", "GOODO", "GOOG", "GOOGL", "GORO", "GOV", "GPC", "GPI", "GPIC", "GPK", "GPN", "GPOR", "GPRE", "GPRK", "GPRO", "GPS", "GPX", "GRA", "GRAM", "GRBK", "GRC", "GREK", "GRFS", "GRID", "GRMN", "GROW", "GRPN", "GRP.U", "GRUB", "GRVY", "GS", "GSB", "GSBC", "GSH", "GSHT", "GSI", "GSIT", "GSJY", "GSK", "GSL", "GSL.B", "GSOL", "GSVC", "GT", "GTE", "GTHX", "GTIM", "GTLS", "GTN", "GTN.A", "GTS", "GTT", "GTY", "GUT", "GUT.C", "GVA", "GWB", "GWGH", "GWPH", "GWR", "GWW", "GXP", "GYB", "GYC", "GYRO", "HABT", "HAE", "HAFC", "HAIN", "HAL", "HALL", "HALO", "HAS", "HASI", "HAWK", "HBAN", "HBANP", "HBB", "HBCP", "HBI", "HBIO", "HBK", "HBM", "HBNC", "HBP", "HCA", "HCAP", "HCAPZ", "HCAP", "HCAPZ", "HCN", "HCOM", "HCOR", "HCN", "HCSG", "HD", "HDB", "HDS", "HE", "HEAR", "HEBT", "HEES", "HEI", "HEI.A", "HELE", "HEP", "HES", "HESM", "HEWK", "HEXO", "HF", "HFBC", "HFBL", "HFC", "HFRO", "HFWA", "HGV", "HHC", "HHS", "HI", "HIBB", "HIFR", "HIFS", "HIG", "HIHO", "HII", "HIIQ", "HIL", "HIMX", "HIQ", "HIVE", "HIX", "HL", "HLF", "HLG", "HLI", "HLIT", "HLM.P", "HLNE", "HLT", "HLX", "HMC", "HMHC", "HMLP", "HMN", "HMNF", "HMNY", "HMST", "HMSY", "HMTV", "HMY", "HNI", "HNNA", "HNRG", "HNP", "HNRG", "HOFT", "HOG", "HOLI", "HOLX", "HOMB", "HON", "HONE", "HOPE", "HOS", "HOTR", "HOV", "HP", "HPE", "HPF", "HPI", "HPJ", "HPP", "HPQ", "HPS", "HQCL", "HQH", "HQL", "HQY", "HR", "HRB", "HRC", "HRTX", "HSC", "HSEA", "HSIC", "HSII", "HSKA", "HSON", "HST", "HSTM", "HSY", "HT", "HTA", "HTBI", "HTBK", "HTBX", "HTD", "HTGC", "HTGM", "HTH", "HTHT", "HTLD", "HTLF", "HTY", "HUBB", "HUBG", "HUBS", "HUM", "HUN", "HURN", "HUSA", "HVBC", "HVT", "HVT.A", "HWBK", "HXL", "HY", "HYB", "HYGS", "HYH", "HYI", "HYMCL", "HYR", "HYT", "HZO", "IAC", "IART", "IBB", "IBC", "IBCP", "IBKC", "IBKR", "IBM", "IBN", "IBOC", "IBP", "ICAD", "ICBK", "ICCC", "ICD", "ICE", "ICFI", "ICL", "ICON", "ICPT", "ICUI", "IDA", "IDA", "IDCC", "IDE", "IDN", "IDRA", "IDSA", "IDSY", "IDT", "IDXG", "IDXX", "IEP", "IESC", "IEX", "IFF", "IFMI", "IFN", "IGD", "IGI", "IGR", "IGT", "IHC", "IHD", "IHG", "IHIT", "IHS", "IHT", "IIIN", "IIJI", "IIM", "IIN", "IIPR", "IIVI", "IKNX", "ILG", "ILMN", "IMAX", "IMDZ", "IMGN", "IMH", "IMI", "IMKTA", "IMMR", "IMMU", "IMNP", "IMOS", "IMPV", "IMRN", "IMRNW", "IMUX", "IMXI", "INAP", "INB", "INBK", "INBKL", "INCY", "INDB", "INDU", "INFN", "INFO", "INFU", "ING", "INGN", "INGR", "INN", "INN.B", "INN.C", "INN.D", "INNL", "INO", "INOD", "INOV", "INPX", "INS", "INSE", "INSG", "INSI", "INSM", "INSY", "INT", "INTC", "INTG", "INTL", "INTU", "INVA", "INVE", "INVN", "INWK", "IONS", "IOSP", "IOTS", "IP", "IPAR", "IPAS", "IPCC", "IPCI", "IPG", "IPGP", "IPHI", "IPI", "IPHS", "IPXL", "IQI", "IR", "IRBT", "IRDM", "IRET", "IRIX", "IRL", "IRM", "IRMD", "IROQ", "IRTC", "ISBC", "ISCA", "ISDR", "ISIG", "ISNS", "ISR", "ISRG", "ISSC", "ISTR", "IT", "ITCI", "ITEK", "ITG", "ITGR", "ITI", "ITIC", "ITRI", "ITRN", "ITT", "ITUB", "ITW", "IVAC", "IVC", "IVH", "IVR", "IVR.A", "IVR.B", "IVR.C", "IVZ", "JACK", "JAG", "JAGX", "JAKK", "JAN", "JASO", "JAZZ", "JBGS", "JBHT", "JBL", "JBLU", "JBN", "JBOH", "JBR", "JBSS", "JBT", "JCAP", "JCE", "JCI", "JCOM", "JCP", "JDD", "JEC", "JEQ", "JFR", "JGH", "JHA", "JHG", "JHI", "JHS", "JHX", "JILL", "JJSF", "JKHY", "JKS", "JLL", "JLS", "JMEI", "JMF", "JMLP", "JMM", "JMP", "JMPB", "JMPC", "JMPLY", "JNCE", "JNJ", "JNPR", "JOE", "JOF", "JOUT", "JPC", "JPI", "JPM", "JPS", "JPT", "JQC", "JRI", "JRO", "JRS", "JRVR", "JSD", "JSM", "JSMD", "JSML", "JSYN", "JTD", "JWN", "K", "KAI", "KALU", "KAMN", "KAR", "KATE", "KBAL", "KBH", "KBR", "KCAP", "KDMN", "KED", "KEG", "KEM", "KEMQ", "KEMS", "KEN", "KEP", "KEQU", "KEX", "KEY", "KEYS", "KEYW", "KF", "KFRC", "KFS", "KFY", "KGC", "KIM", "KIM.I", "KIM.J", "KIM.K", "KINS", "KIN", "KIN", "KIRK", "KLAC", "KMB", "KMI", "KMT", "KMX", "KN", "KNDI", "KNL", "KNOP", "KNSL", "KNX", "KO", "KODK", "KOF", "KONA", "KOP", "KOPN", "KORS", "KOSS", "KPTI", "KR", "KRA", "KRC", "KREF", "KRG", "KRMA", "KRMD", "KRNT", "KRNY", "KRO", "KRP", "KSS", "KSU", "KT", "KTF", "KTH", "KTN", "KTOS", "KTP", "KW", "KWN", "KWR", "KYE", "KYN", "KYN.F", "KYO", "L", "LABL", "LADR", "LAKE", "LAMR", "LANC", "LAND", "LANDP", "LARK", "LASR", "LAUR", "LAZ", "LB", "LBAI", "LBRDA", "LBRDK", "LBTYA", "LBTYB", "LBTYK", "LC", "LCI", "LCII", "LCNB", "LCUT", "LDL", "LDOS", "LE", "LEA", "LEAF", "LECO", "LEE", "LEG", "LEGH", "LEGS", "LEJU", "LEN", "LEN.B", "LEO", "LFC", "LFUS", "LGF.A", "LGF.B", "LGI", "LGIH", "LGL", "LHCG", "LHO", "LHO.I", "LHO.J", "LIFE", "LII", "LINC", "LIND", "LINE", "LION", "LITE", "LIVN", "LKFN", "LKQ", "LL", "LLL", "LLNW", "LLY", "LM", "LMAT", "LMB", "LMHA", "LMHB", "LMLP", "LMNR", "LMNX", "LNC", "LNN", "LNT", "LNTH", "LOAN", "LOB", "LOCO", "LOGI", "LOPE", "LOR", "LOVE", "LOW", "LPI", "LPL", "LPLA", "LPNT", "LPSN", "LPT", "LPX", "LRN", "LSBK", "LSCC", "LSTR", "LSXMA", "LSXMB", "LSXMK", "LTC", "LTXB", "LUB", "LUK", "LUNA", "LUV", "LUX", "LVLT", "LWAY", "LXFR", "LXFT", "LXRX", "LXU", "LYB", "LYG", "LYTS", "M", "MA", "MAA", "MAC", "MAIN", "MAN", "MANH", "MANT", "MANU", "MAR", "MAS", "MAT", "MATR", "MATX", "MAV", "MAXR", "MAYS", "MB", "MBA", "MBFIP", "MBI", "MBII", "MBIN", "MBINO", "MBINP", "MBIO", "MBTF", "MBT", "MBUU", "MBWM", "MC", "MCB", "MCBC", "MCBK", "MCD", "MCF", "MCHP", "MCHX", "MCI", "MCK", "MCO", "MCR", "MCRI", "MCS", "MCY", "MD", "MDB", "MDC", "MDCA", "MDCO", "MDGL", "MDLQ", "MDLX", "MDP", "MDR", "MDRX", "MDSO", "MDT", "MDU", "MEC", "MED", "MEDP", "MEET", "MEI", "MEIP", "MELI", "MEOH", "MER.PK", "MESA", "MET", "METC", "MFA", "MFA.B", "MFC", "MFD", "MFG", "MFIN", "MFINL", "MFL", "MFM", "MFNC", "MFT", "MG", "MGA", "MGEN", "MGEE", "MGLN", "MGM", "MGNX", "MGP", "MGR", "MGRC", "MGT", "MHD", "MHE", "MHF", "MHH", "MHI", "MHK", "MHLA", "MHLD", "MHN", "MHNC", "MHO", "MIC", "MICR", "MIDD", "MIE", "MIII", "MIIIU", "MIIIW", "MIK", "MILN", "MIME", "MIN", "MITK", "MITL", "MITT", "MITT.A", "MITT.B", "MIXT", "MIZ", "MKC", "MKGI", "MKL", "MKSI", "MKTX", "MLAB", "MLHR", "MLI", "MLM", "MLND", "MLP", "MLR", "MMC", "MMD", "MMI", "MMLP", "MMM", "MMS", "MMSI", "MMT", "MMU", "MN", "MNDO", "MNK", "MNKD", "MNOV", "MNP", "MNST", "MNTA", "MNTX", "MO", "MOBL", "MOFG", "MOG.A", "MOG.B", "MOH", "MORN", "MOS", "MOV", "MPA", "MPAA", "MPB", "MPC", "MPLX", "MPO", "MPV", "MPW", "MPWR", "MQT", "MQY", "MRC", "MRCC", "MRCY", "MRGR", "MRIN", "MRK", "MRLN", "MRNS", "MRO", "MRSN", "MRT", "MRTN", "MRTX", "MRVL", "MS", "MSA", "MSB", "MSBF", "MSBI", "MSCA", "MSCC", "MSCI", "MSD", "MSEX", "MSF", "MSFT", "MSG", "MSGN", "MSI", "MSL", "MSM", "MSN", "MSON", "MSTR", "MT", "MTB", "MTBC", "MTBCP", "MTC", "MTCH", "MTD", "MTDR", "MTEM", "MTEX", "MTG", "MTH", "MTL", "MTL.P", "MTN", "MTOR", "MTR", "MTRN", "MTRX", "MTSC", "MTSI", "MTSL", "MTT", "MTU", "MTW", "MTX", "MTZ", "MU", "MUA", "MUC", "MUE", "MUFG", "MUI", "MUJ", "MUR", "MUSA", "MUX", "MVC", "MVF", "MVO", "MVT", "MWA", "MX", "MXC", "MXE", "MXF", "MXL", "MYC", "MYD", "MYE", "MYF", "MYGN", "MYI", "MYJ", "MYL", "MYN", "MYO", "MYOK", "MYSZ", "NAII", "NAN", "NAO", "NAT", "NAV", "NAVB", "NAVI", "NBBC", "NBHC", "NBIX", "NBL", "NBR", "NBRV", "NBTB", "NC", "NCBS", "NCI", "NCLH", "NCMI", "NCOM", "NCV", "NCZ", "NDAQ", "NDLS", "NDSN", "NE", "NEA", "NEE", "NEFF", "NEM", "NEN", "NEO", "NEOG", "NEOS", "NEOT", "NEPT", "NERV", "NESR", "NETE", "NEU", "NEV", "NEWR", "NFBK", "NFEC", "NFG", "NFJ", "NFLX", "NG", "NGD", "NGG", "NGL", "NGL.B", "NGM", "NGS", "NGVC", "NGVT", "NHC", "NHI", "NHLD", "NHS", "NHTC", "NI", "NICE", "NICK", "NID", "NIE", "NILE", "NIM", "NINE", "NJR", "NKE", "NKSH", "NKTR", "NNBR", "NNC", "NNI", "NNN", "NNVC", "NOA", "NOC", "NODK", "NOG", "NOM", "NOV", "NOVN", "NOVT", "NOW", "NP", "NPK", "NPO", "NPTN", "NR", "NRCG", "NRG", "NRIM", "NRP", "NRT", "NRZ", "NS", "NSA", "NSC", "NSIT", "NSL", "NSP", "NSPR", "NSPR.WS.B", "NSS", "NSTG", "NSU", "NTAP", "NTB", "NTC", "NTCT", "NTEC", "NTES", "NTRI", "NTRS", "NTWK", "NUAN", "NUE", "NUM", "NUO", "NUS", "NUV", "NVCN", "NVCR", "NVDA", "NVEC", "NVEE", "NVFY", "NVGS", "NVMI", "NVRO", "NVTA", "NWBI", "NWE", "NWFL", "NWHM", "NWL", "NWL", "NWN", "NWPX", "NWS", "NWSA", "NX", "NXC", "NXEO", "NXEOU", "NXEOW", "NXJ", "NXN", "NXP", "NXPI", "NXQ", "NXR", "NYCB", "NYMT", "NYMTN", "NYMTO", "NYMTP", "NYNY", "NYRT", "NYT", "NYV", "NZF", "O", "OA", "OAS", "OBAS", "OBCI", "OBE", "OBLN", "OBNK", "OC", "OCC", "OCFC", "OCLR", "OCN", "OCSI", "OCSL", "OCUL", "ODC", "ODFL", "ODP", "OEC", "OFC", "OFED", "OFG", "OFG.A", "OFG.B", "OFG.D", "OFG", "OFS", "OGE", "OGS", "OHI", "OI", "OIA", "OII", "OIIM", "OIS", "OKE", "OKSB", "OLBK", "OLED", "OLLI", "OLN", "OLP", "OMAB", "OMAM", "OMC", "OMCL", "OMER", "OMEX", "OMF", "OMI", "OMN", "ON", "ONB", "ONCE", "ONCS", "ONDK", "ONEQ", "OOMA", "OPB", "OPGN", "OPHT", "OPK", "OPNT", "OPOF", "OPP", "OPTN", "OPY", "ORA", "ORAN", "ORBC", "ORBK", "ORC", "ORCL", "OREX", "ORG", "ORI", "ORIT", "ORLY", "ORMP", "ORN", "ORRF", "OSB", "OSBC", "OSG", "OSIS", "OSK", "OSN", "OSUR", "OTEX", "OTIC", "OTTR", "OVAS", "OVBC", "OVID", "OVLY", "OXBR", "OXBRW", "OXFD", "OXLC", "OXM", "OXY", "OZM", "PAA", "PAAS", "PAC", "PACB", "PACW", "PAG", "PAGP", "PAH", "PAHC", "PAM", "PANL", "PANW", "PAR", "PARR", "PAY", "PAYC", "PAYX", "PB", "PBA", "PBBI", "PBF", "PBFX", "PBH", "PBHC", "PBI", "PBIB", "PBIP", "PBPB", "PBR", "PBT", "PBTS", "PBYI", "PCAR", "PCBK", "PCCC", "PCG", "PCH", "PCI", "PCK", "PCM", "PCMI", "PCN", "PCOM", "PCRX", "PCSB", "PCTI", "PCTY", "PCYG", "PDL", "PDS", "PDT", "PE", "PEB", "PEB.C", "PEB.D", "PEB.E", "PEB.F", "PED", "PEG", "PEGA", "PEI", "PEI.B", "PEI.C", "PEI.D", "PENN", "PEO", "PEP", "PER", "PES", "PESI", "PETQ", "PETS", "PF", "PFBC", "PFBI", "PFD", "PFE", "PFG", "PFH", "PFIE", "PFIN", "PFIS", "PFL", "PFMT", "PFN", "PFNX", "PFO", "PFPT", "PFS", "PFSI", "PFSW", "PG", "PGC", "PGNX", "PGP", "PGR", "PGRE", "PGTI", "PGTI", "PH", "PHH", "PHI", "PHK", "PHM", "PHT", "PHX", "PI", "PIH", "PINC", "PIR", "PIXY", "PJT", "PK", "PKD", "PKE", "PKG", "PKI", "PKOH", "PKX", "PLAB", "PLAY", "PLCE", "PLD", "PLM", "PLMT", "PLT", "PLUG", "PLUS", "PLW", "PM", "PMC", "PMF", "PML", "PMT", "PMT.A", "PMT.B", "PMTS", "PMX", "PNC", "PNF", "PNFP", "PNK", "PNM", "PNNT", "PNQI", "PNR", "PNTG", "PNW", "PODD", "POL", "POLA", "POOL", "POR", "POST", "POWL", "POWR", "POZN", "PPBI", "PPC", "PPDF", "PPG", "PPL", "PPSI", "PPT", "PPX", "PQ", "PRA", "PRAA", "PRAH", "PRAN", "PRFT", "PRGO", "PRGS", "PRGX", "PRIM", "PRK", "PRLB", "PRMW", "PRO", "PROC", "PROV", "PRPH", "PRPO", "PRSC", "PRSS", "PRTA", "PRTK", "PRTO", "PRTY", "PRU", "PSA", "PSA.A", "PSA.B", "PSA.C", "PSA.D", "PSA.E", "PSA.F", "PSA.G", "PSA.U", "PSA.V", "PSA.W", "PSA.X", "PSA.Y", "PSA.Z", "PSB", "PSB.T", "PSB.U", "PSB.V", "PSB.W", "PSC", "PSDO", "PSEC", "PSET", "PSF", "PSIX", "PSMT", "PSO", "PSTB", "PSTG", "PSTI", "PSX", "PTC", "PTCT", "PTEN", "PTER", "PTHN", "PTI", "PTIE", "PTLA", "PTMN", "PTN", "PTSI", "PTX", "PTY", "PUB", "PUMP", "PVAC", "PVBC", "PVG", "PVH", "PWR", "PXD", "PYN", "PYS", "PYT", "PZC", "PZE", "PZN", "Q", "QCOM", "QCRH", "QD", "QDEL", "QEP", "QGEN", "QHC", "QIPT", "QLYS", "QNST", "QQQX", "QRHC", "QRTEA", "QRVO", "QSR", "QTNA", "QTNT", "QTS", "QTWO", "QUAD", "QUIK", "QUMU", "QUNR", "QURE", "R", "RACE", "RAD", "RADA", "RAI", "RAIL", "RAIN", "RAND", "RAPT", "RATE", "RAVE", "RAVN", "RBA", "RBB", "RBC", "RBCAA", "RBCN", "RBNC", "RCII", "RCKT", "RCL", "RCM", "RCMT", "RCON", "RDC", "RDFN", "RDHL", "RDI", "RDIB", "RDNT", "RDUS", "RDY", "RE", "REG", "REGI", "REGN", "REI", "REIS", "RELL", "REN", "REPH", "RES", "RESI", "RESN", "RETA", "REVG", "REX", "REXR", "REXR.A", "REXR.B", "REXR.C", "RF", "RFI", "RFIL", "RFP", "RFTA", "RGA", "RGCO", "RGEN", "RGLD", "RGLS", "RGNX", "RGR", "RGS", "RGT", "RH", "RHI", "RHP", "RHT", "RIBT", "RICK", "RIG", "RIGL", "RILY", "RILYL", "RILYZ", "RIO", "RIOT", "RIV", "RJF", "RL", "RLGT", "RLGY", "RLH", "RLI", "RLJ", "RM", "RMAX", "RMBL", "RMCF", "RMD", "RMGN", "RMP", "RMPL", "RMT", "RMTI", "RNDB", "RNET", "RNG", "RNGR", "RNST", "RNWK", "ROAN", "ROCK", "ROG", "ROIC", "ROKU", "ROL", "ROLL", "ROP", "ROSE", "ROSEU", "ROSEW", "ROST", "ROX", "RPAI", "RPM", "RPT", "RPT.D", "RRGB", "RRD", "RRTS", "RS", "RSG", "RSLS", "RSO", "RSO.A", "RSO.B", "RSO.C", "RST", "RT", "RTIX", "RTN", "RTRX", "RUBI", "RUN", "RUSHA", "RUSHB", "RUTH", "RVEN", "RVI", "RVLT", "RVNC", "RVP", "RVSB", "RWLK", "RWT", "RXII", "RXN", "RY", "RYAAY", "RYAM", "RYI", "RYN", "RYTM", "S", "SA", "SAB", "SABR", "SAEX", "SAFE", "SAFM", "SAFT", "SAGE", "SAH", "SAIA", "SAIC", "SAIL", "SAL", "SALE", "SALM", "SAM", "SAN", "SAND", "SANM", "SANW", "SAP", "SAR", "SASR", "SATS", "SAVA", "SB", "SBAC", "SBFG", "SBGI", "SBH", "SBI", "SBLK", "SBLKZ", "SBNA", "SBNB", "SBNY", "SBOW", "SBPH", "SBR", "SBRA", "SBS", "SBSI", "SBUX", "SC", "SCCO", "SCD", "SCHL", "SCHN", "SCHW", "SCI", "SCKT", "SCL", "SCM", "SCMP", "SCON", "SCOR", "SCPH", "SCS", "SCVL", "SCWX", "SCX", "SCYX", "SD", "SDI", "SDLP", "SE", "SEAS", "SEE", "SEIC", "SELB", "SELF", "SEM", "SEMG", "SENEA", "SENEB", "SERV", "SESN", "SF", "SFBS", "SFE", "SFIX", "SFL", "SFLY", "SFM", "SFNC", "SFR", "SFS", "SFST", "SFUN", "SGA", "SGB", "SGBX", "SGC", "SGEN", "SGH", "SGLB", "SGLBW", "SGMA", "SGMO", "SGMS", "SGOC", "SGRP", "SGRY", "SHAK", "SHBI", "SHEN", "SHG", "SHIP", "SHIPW", "SHLD", "SHLDW", "SHLM", "SHLX", "SHO", "SHO.E", "SHO.F", "SHOP", "SHOS", "SHPG", "SHSP", "SHW", "SID", "SIG", "SIFY", "SIGM", "SINA", "SINO", "SIR", "SIRI", "SITE", "SITO", "SIVB", "SIX", "SJI", "SJM", "SJR", "SJT", "SKM", "SKT", "SKX", "SKYS", "SLAB", "SLB", "SLCA", "SLCT", "SLDB", "SLG", "SLGN", "SLIM", "SLM", "SLMBP", "SLNO", "SLNOW", "SLP", "SLQD", "SLRC", "SLS", "SM", "SMBC", "SMCI", "SMED", "SMFG", "SMG", "SMHI", "SMIT", "SMM", "SMP", "SMPL", "SMRT", "SMSI", "SMTC", "SN", "SNA", "SNAP", "SNBC", "SNBR", "SNC", "SNCR", "SND", "SNDR", "SNDX", "SNE", "SNES", "SNFCA", "SNGX", "SNGXW", "SNH", "SNHNI", "SNHNL", "SNHY", "SNI", "SNMX", "SNN", "SNOA", "SNOAW", "SNP", "SNPS", "SNR", "SNSS", "SNV", "SNV.C", "SNX", "SODA", "SOHU", "SOI", "SOJA", "SOJB", "SOL", "SON", "SONA", "SONC", "SOR", "SORL", "SP", "SPA", "SPAN", "SPAR", "SPB", "SPCB", "SPEX", "SPFI", "SPG", "SPGI", "SPH", "SPLK", "SPLP", "SPLP.A", "SPN", "SPNE", "SPR", "SPRO", "SPTN", "SPWH", "SPXC", "SPXX", "SQ", "SR", "SRAX", "SRC", "SRC.A", "SRCI", "SRCL", "SRCE", "SRCLP", "SRDX", "SRE", "SREV", "SRF", "SRG", "SRI", "SRLP", "SRNE", "SRPT", "SRRA", "SRT", "SRTS", "SRUN", "SRUNU", "SRUNW", "SSB", "SSC", "SSKN", "SSL", "SSNC", "SSP", "SSRM", "SSTI", "SSTK", "SSW", "SSW.D", "SSW.E", "SSW.G", "SSW.H", "SSYS", "ST", "STAG", "STAR", "STAR.D", "STAR.G", "STAR.I", "STB", "STBA", "STBZ", "STC", "STE", "STFC", "STI", "STKL", "STKS", "STL", "STLD", "STM", "STML", "STMP", "STN", "STNG", "STON", "STOR", "STRA", "STRL", "STRM", "STRT", "STT", "STWD", "STX", "STXB", "STZ", "STZ.B", "SU", "SUI", "SUMR", "SUN", "SUNS", "SUP", "SUPN", "SURG", "SVA", "SVBI", "SVM", "SVRA", "SVT", "SWCH", "SWI", "SWIR", "SWJ", "SWK", "SWM", "SWN", "SWX", "SXC", "SXCP", "SXE", "SXI", "SXT", "SYBT", "SYF", "SYK", "SYKE", "SYMC", "SYN", "SYNA", "SYNC", "SYNL", "SYPR", "SYRS", "SYT", "SYX", "SYY", "SZC", "T", "TA", "TACO", "TACT", "TAIT", "TALO", "TAP", "TARO", "TAST", "TAT", "TATT", "TAX", "TAYD", "TBBK", "TBI", "TBK", "TBNK", "TBPH", "TCBI", "TCBIL", "TCBIP", "TCBK", "TCCO", "TCFC", "TCI", "TCMD", "TCO", "TCO.J", "TCON", "TCP", "TCPC", "TCRD", "TCRX", "TCRZ", "TCS", "TCS", "TCTZF", "TD", "TDC", "TDE", "TDF", "TDOC", "TDS", "TDW", "TDY", "TECD", "TECH", "TECK", "TEF", "TEGP", "TEI", "TEL", "TELL", "TEN", "TENX", "TEO", "TER", "TERP", "TESS", "TEUM", "TEX", "TFSL", "TFX", "TG", "TGA", "TGB", "TGC", "TGEN", "TGH", "TGI", "TGP", "TGP.A", "TGT", "TGTX", "THC", "THFF", "THG", "THGA", "THM", "THO", "THQ", "THR", "THRM", "THS", "THST", "THW", "TIER", "TIF", "TIG", "TIK", "TILE", "TIPT", "TISI", "TITN", "TIVO", "TJX", "TK", "TKAT", "TKC", "TKR", "TLF", "TLGT", "TLK", "TLND", "TLPH", "TLRA", "TLRD", "TLYS", "TM", "TMHC", "TMK", "TMK.B", "TMK.C", "TMK.H", "TMO", "TMP", "TMST", "TMUS", "TNC", "TNET", "TNK", "TNP", "TNP.B", "TNP.C", "TNP.D", "TNP.E", "TNTR", "TNXP", "TOCA", "TOL", "TOO", "TOO.A", "TOO.B", "TOPS", "TORM", "TOT", "TOWR", "TPB", "TPC", "TPH", "TPL", "TPRE", "TPR", "TPVG", "TPX", "TPZ", "TR", "TRC", "TRCB", "TRCH", "TREE", "TREX", "TRGP", "TRHC", "TRI", "TRIB", "TRIL", "TRIP", "TRMB", "TRMK", "TRN", "TRNC", "TRNO", "TRNS", "TROV", "TROX", "TRP", "TRQ", "TRS", "TRST", "TRT", "TRTN", "TRTN.A", "TRTN.B", "TRTN.C", "TRTN.D", "TRTX", "TRU", "TRUP", "TRVG", "TRV", "TS", "TSBK", "TSCO", "TSE", "TSEM", "TSLA", "TSLX", "TSM", "TSN", "TSQ", "TSRI", "TSRO", "TSS", "TST", "TSU", "TTC", "TTEC", "TTEK", "TTGT", "TTI", "TTM", "TTMI", "TTNP", "TTOO", "TTP", "TTPH", "TTS", "TTWO", "TU", "TUES", "TUP", "TV", "TVE", "TVPT", "TVTY", "TWI", "TWIN", "TWLO", "TWNK", "TWOU", "TWTR", "TX", "TXMD", "TXN", "TXRH", "TXT", "TY", "TYHT", "TYL", "UA", "UAA", "UAL", "UAMY", "UAN", "UBA", "UBCP", "UBFO", "UBNT", "UBOH", "UBP", "UBP.H", "UBP.K", "UBSH", "UBSI", "UCBA", "UCBI", "UCP", "UCTT", "UFI", "UFPI", "UFPT", "UFS", "UGI", "UHAL", "UHAL.B", "UHS", "UHT", "UIHC", "UIS", "UL", "ULBI", "ULTA", "ULTI", "UMBF", "UMC", "UMPQ", "UN", "UNAM", "UNB", "UNF", "UNFI", "UNH", "UNIT", "UNM", "UNMA", "UNP", "UNT", "UNTY", "UNVR", "UPL", "UPLD", "UPS", "URBN", "URG", "URI", "USA", "USAC", "USAK", "USAP", "USAS", "USB", "USB.A", "USB.H", "USB.M", "USB.O", "USB.P", "USCR", "USDP", "USEG", "USFD", "USG", "USLB", "USM", "USNA", "USPH", "USX", "UTF", "UTI", "UTL", "UTMD", "UTSI", "UTX", "UVE", "UVSP", "UVV", "UWMC", "VAC", "VALE", "VALU", "VALX", "VBF", "VBFC", "VC", "VCEL", "VCF", "VCO", "VCYT", "VEC", "VEEV", "VEON", "VER", "VER.F", "VERI", "VET", "VG", "VGIT", "VGM", "VGR", "VGZ", "VHC", "VHI", "VIA", "VIAB", "VICI", "VIPS", "VIRC", "VIRT", "VISA", "VIST", "VIV", "VKQ", "VLO", "VLP", "VLRS", "VLRX", "VLY", "VLY.A", "VLY.WS", "VMC", "VMI", "VNCE", "VNDA", "VNET", "VNO", "VNO.G", "VNO.I", "VNO.K", "VNO.L", "VNOM", "VNRX", "VOC", "VOD", "VOLC", "VPG", "VRA", "VRAY", "VRDN", "VREX", "VRIG", "VRML", "VRNS", "VRNT", "VRX", "VSAT", "VSEC", "VSH", "VSI", "VSM", "VSTM", "VSTO", "VTR", "VVC", "VVV", "VYGR", "VZ", "WAAS", "WAB", "WABC", "WAFD", "WAGE", "WAIR", "WAL", "WASH", "WAT", "WATT", "WB", "WBA", "WBC", "WBK", "WBS", "WBT", "WCC", "WCFB", "WCG", "WCN", "WD", "WDAY", "WDFC", "WDR", "WEA", "WEC", "WEYS", "WF", "WFC", "WFC.J", "WFC.L", "WFC.N", "WFC.O", "WFC.P", "WFC.Q", "WFC.R", "WFC.W", "WGO", "WHD", "WHF", "WHFBL", "WHG", "WHLM", "WHLR", "WHLRD", "WHLRP", "WHR", "WIA", "WIFI", "WILC", "WIN", "WINA", "WING", "WINS", "WIRE", "WIT", "WIW", "WIX", "WK", "WLB", "WLTW", "WM", "WMB", "WMC", "WMGI", "WMK", "WMS", "WMT", "WNC", "WNEB", "WNS", "WOOD", "WOR", "WOW", "WPC", "WPG", "WPP", "WPX", "WR", "WRB", "WRB.B", "WRB.C", "WRB.D", "WRB.E", "WRE", "WRI", "WRK", "WRLD", "WRT", "WSBC", "WSBF", "WSC", "WSFS", "WSM", "WSO", "WSO.B", "WSR", "WST", "WSTC", "WSTG", "WSTL", "WTBA", "WTFC", "WTFCM", "WTI", "WTM", "WTR", "WTS", "WTT", "WTTR", "WTW", "WU", "WVE", "WVFC", "WVVI", "WVVIP", "WWD", "WWE", "WWR", "WWW", "WY", "WYND", "WYNN", "WYY", "X", "XAN", "XAN.C", "XBIT", "XCRA", "XEC", "XEL", "XENT", "XFLT", "XHR", "XIN", "XL", "XLRN", "XNCR", "XNET", "XOG", "XOM", "XOMA", "XOMAO", "XPER", "XPL", "XRAY", "XRF", "XRX", "XSPA", "XTLB", "XYL", "Y", "YELP", "YEXT", "YIN", "YORW", "YPF", "YRCW", "YRD", "YUM", "YUMC", "YY", "ZAYO", "ZBH", "ZBK", "ZBRA", "ZEAL", "ZEN", "ZEUS", "ZF", "ZFGN", "ZG", "ZGNX", "ZION", "ZIONW", "ZIONZ", "ZIOP", "ZIXI", "ZKIN", "ZLTQ", "ZMH", "ZN", "ZNGA", "ZNH", "ZNWAA", "ZOES", "ZTO", "ZTR", "ZTS", "ZX", "ZYME")) AS u WHERE CAST(date AS DATE) >= DATE '2018-01-01' AND CAST(date AS DATE) < DATE '2019-01-01' AND price IS NOT NULL AND ticker IN (SELECT ticker FROM fs_tickers)), monthly_returns AS (WITH monthly_last AS (SELECT ticker, date_trunc('month', date) AS month_start, price, row_number() OVER (PARTITION BY ticker, date_trunc('month', date) ORDER BY date DESC) AS rn FROM daily_prices), monthly_close AS (SELECT ticker, month_start, price AS month_end_price FROM monthly_last WHERE rn = 1) SELECT ticker, CAST(month_start AS DATE) AS month, ((month_end_price / lag(month_end_price) OVER (PARTITION BY ticker ORDER BY month_start)) - 1) * 100 AS monthly_return_pct FROM monthly_close) SELECT 'tab1_daily_prices' AS tab_name, CAST(date AS VARCHAR) AS period, ticker, price, CAST(NULL AS DOUBLE) AS monthly_return_pct FROM daily_prices UNION ALL SELECT 'tab2_monthly_returns' AS tab_name, CAST(month AS VARCHAR) AS period, ticker, CAST(NULL AS DOUBLE) AS price, monthly_return_pct FROM monthly_returns ORDER BY tab_name, ticker, period'''

con = duckdb.connect()
con.execute("CREATE OR REPLACE VIEW prices_raw AS SELECT * FROM read_csv_auto('./Datasets/prices-2012-2018.csv')")
df = con.execute(SQL).fetch_df()

daily_df = df[df['tab_name'] == 'tab1_daily_prices'].copy()
monthly_df = df[df['tab_name'] == 'tab2_monthly_returns'].copy()

daily_df['period'] = pd.to_datetime(daily_df['period'])
monthly_df['period'] = monthly_df['period'].astype(str)

price_min = float(daily_df['price'].min()) if not daily_df.empty else None
price_max = float(daily_df['price'].max()) if not daily_df.empty else None

ticker_count = int(daily_df['ticker'].nunique()) if not daily_df.empty else 0
daily_rows = int(len(daily_df))
monthly_rows = int(len(monthly_df))
latest_day = daily_df['period'].max().strftime('%Y-%m-%d') if not daily_df.empty else ''
first_day = daily_df['period'].min().strftime('%Y-%m-%d') if not daily_df.empty else ''

monthly_non_null = monthly_df.dropna(subset=['monthly_return_pct']).copy()
best_row = monthly_non_null.loc[monthly_non_null['monthly_return_pct'].idxmax()] if not monthly_non_null.empty else None
worst_row = monthly_non_null.loc[monthly_non_null['monthly_return_pct'].idxmin()] if not monthly_non_null.empty else None

# small chart series: average daily price across all tickers by date, average monthly return by month
avg_daily = daily_df.groupby('period', as_index=False)['price'].mean().sort_values('period')
avg_monthly = monthly_non_null.groupby('period', as_index=False)['monthly_return_pct'].mean().sort_values('period')

def to_js_points_date(df_, xcol, ycol):
    return [{'x': pd.to_datetime(x).strftime('%Y-%m-%d'), 'y': None if pd.isna(y) else round(float(y), 4)} for x, y in zip(df_[xcol], df_[ycol])]

def to_js_points_cat(df_, xcol, ycol):
    return [{'x': str(x), 'y': None if pd.isna(y) else round(float(y), 4)} for x, y in zip(df_[xcol], df_[ycol])]

# top movers summary
summary_monthly = monthly_non_null.groupby('ticker', as_index=False).agg(avg_monthly_return=('monthly_return_pct', 'mean'), best_month=('monthly_return_pct', 'max'), worst_month=('monthly_return_pct', 'min'))
summary_monthly = summary_monthly.sort_values('avg_monthly_return', ascending=False)

html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Financial Services Prices & Monthly Returns - 2018</title>
<style>
body {{ font-family: Arial, Helvetica, sans-serif; margin: 0; background: #f4f7fb; color: #1f2937; }}
.container {{ max-width: 1440px; margin: 0 auto; padding: 24px; }}
.header {{ background: linear-gradient(135deg, #0f172a, #1d4ed8); color: white; padding: 24px; border-radius: 16px; box-shadow: 0 10px 30px rgba(0,0,0,.15); }}
.header h1 {{ margin: 0 0 8px 0; font-size: 30px; }}
.header p {{ margin: 0; opacity: .92; }}
.kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 16px; margin: 20px 0; }}
.card {{ background: white; border-radius: 14px; padding: 18px; box-shadow: 0 4px 18px rgba(15,23,42,.08); }}
.card .label {{ font-size: 12px; text-transform: uppercase; letter-spacing: .08em; color: #64748b; margin-bottom: 8px; }}
.card .value {{ font-size: 28px; font-weight: 700; }}
.card .sub {{ margin-top: 6px; color: #64748b; font-size: 13px; }}
.grid2 {{ display: grid; grid-template-columns: 1.4fr 1fr; gap: 16px; margin-bottom: 20px; }}
.chart-card {{ background: white; border-radius: 14px; padding: 18px; box-shadow: 0 4px 18px rgba(15,23,42,.08); }}
.chart-title {{ font-size: 16px; font-weight: 700; margin-bottom: 10px; }}
.tabs {{ display: flex; gap: 10px; margin: 16px 0; flex-wrap: wrap; }}
.tab-btn {{ border: none; background: #dbeafe; color: #1d4ed8; padding: 10px 16px; border-radius: 999px; cursor: pointer; font-weight: 700; }}
.tab-btn.active {{ background: #1d4ed8; color: white; }}
.tab-panel {{ display: none; }}
.tab-panel.active {{ display: block; }}
.controls {{ display: flex; gap: 12px; flex-wrap: wrap; align-items: center; margin-bottom: 12px; }}
input, select {{ padding: 10px 12px; border: 1px solid #cbd5e1; border-radius: 10px; background: white; }}
.table-wrap {{ background: white; border-radius: 14px; padding: 12px; box-shadow: 0 4px 18px rgba(15,23,42,.08); overflow: auto; }}
table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
thead th {{ position: sticky; top: 0; background: #eff6ff; color: #0f172a; z-index: 1; }}
th, td {{ padding: 10px 12px; border-bottom: 1px solid #e2e8f0; text-align: left; white-space: nowrap; }}
tbody tr:hover {{ background: #f8fafc; }}
.small {{ font-size: 12px; color: #64748b; }}
.badge {{ display: inline-block; padding: 4px 8px; border-radius: 999px; background: #e2e8f0; font-size: 12px; font-weight: 700; }}
.pos {{ color: #15803d; font-weight: 700; }}
.neg {{ color: #b91c1c; font-weight: 700; }}
.footer {{ margin-top: 14px; color: #64748b; font-size: 12px; }}
canvas {{ width: 100%; height: 320px; }}
@media (max-width: 1024px) {{ .grid2 {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>Financial Services Stocks in 2018</h1>
    <p>Interactive view of daily prices and monthly returns for tickers found in <strong>SHARADAR-TICKERS.csv</strong> with sector = <strong>Financial Services</strong>, joined to <strong>prices-2012-2018.csv</strong>.</p>
  </div>

  <div class="kpis">
    <div class="card"><div class="label">Financial Services Tickers</div><div class="value">{ticker_count}</div><div class="sub">Matched tickers with 2018 prices</div></div>
    <div class="card"><div class="label">Daily Price Rows</div><div class="value">{daily_rows:,}</div><div class="sub">{first_day} to {latest_day}</div></div>
    <div class="card"><div class="label">Monthly Return Rows</div><div class="value">{monthly_rows:,}</div><div class="sub">Includes first-month null returns where applicable</div></div>
    <div class="card"><div class="label">Price Range</div><div class="value">{'' if price_min is None else f'${price_min:,.2f} - ${price_max:,.2f}'}</div><div class="sub">Across all filtered daily prices</div></div>
  </div>

  <div class="grid2">
    <div class="chart-card">
      <div class="chart-title">Average Daily Price Across All Matched Tickers</div>
      <canvas id="dailyChart"></canvas>
    </div>
    <div class="chart-card">
      <div class="chart-title">Average Monthly Return Across All Matched Tickers</div>
      <canvas id="monthlyChart"></canvas>
      <div class="small" style="margin-top:10px;">
        Best monthly move: {'' if best_row is None else f"<span class='pos'>{best_row['ticker']} {best_row['period']}: {best_row['monthly_return_pct']:.2f}%</span>"}<br>
        Worst monthly move: {'' if worst_row is None else f"<span class='neg'>{worst_row['ticker']} {worst_row['period']}: {worst_row['monthly_return_pct']:.2f}%</span>"}
      </div>
    </div>
  </div>

  <div class="chart-card" style="margin-bottom:20px;">
    <div class="chart-title">Top Tickers by Average Monthly Return</div>
    <div class="table-wrap" style="max-height:320px;">
      <table>
        <thead><tr><th>Ticker</th><th>Avg Monthly Return %</th><th>Best Month %</th><th>Worst Month %</th></tr></thead>
        <tbody>
          {''.join(f"<tr><td>{r.ticker}</td><td class='{'pos' if r.avg_monthly_return >= 0 else 'neg'}'>{r.avg_monthly_return:.2f}%</td><td class='pos'>{r.best_month:.2f}%</td><td class='neg'>{r.worst_month:.2f}%</td></tr>" for r in summary_monthly.itertuples(index=False))}
        </tbody>
      </table>
    </div>
  </div>

  <div class="tabs">
    <button class="tab-btn active" data-tab="daily">Tab 1: Daily Prices</button>
    <button class="tab-btn" data-tab="monthly">Tab 2: Monthly Returns</button>
  </div>

  <div id="daily" class="tab-panel active">
    <div class="controls">
      <input type="text" id="dailySearch" placeholder="Search ticker or date...">
      <select id="dailyTickerFilter"><option value="">All tickers</option></select>
      <span class="badge">Rows: {daily_rows:,}</span>
    </div>
    <div class="table-wrap" style="max-height:700px;">
      <table id="dailyTable">
        <thead><tr><th data-sort="period">Date</th><th data-sort="ticker">Ticker</th><th data-sort="price">Price</th></tr></thead>
        <tbody>
          {''.join(f"<tr><td>{d.period.strftime('%Y-%m-%d')}</td><td>{d.ticker}</td><td>{d.price:.6f}</td></tr>" for d in daily_df.sort_values(['ticker','period']).itertuples(index=False))}
        </tbody>
      </table>
    </div>
  </div>

  <div id="monthly" class="tab-panel">
    <div class="controls">
      <input type="text" id="monthlySearch" placeholder="Search ticker or month...">
      <select id="monthlyTickerFilter"><option value="">All tickers</option></select>
      <span class="badge">Rows: {monthly_rows:,}</span>
    </div>
    <div class="table-wrap" style="max-height:700px;">
      <table id="monthlyTable">
        <thead><tr><th data-sort="period">Month</th><th data-sort="ticker">Ticker</th><th data-sort="monthly_return_pct">Monthly Return %</th></tr></thead>
        <tbody>
          {''.join(f"<tr><td>{m.period}</td><td>{m.ticker}</td><td class='{'pos' if (pd.notna(m.monthly_return_pct) and m.monthly_return_pct >= 0) else 'neg' if pd.notna(m.monthly_return_pct) else ''}'>{'' if pd.isna(m.monthly_return_pct) else f'{m.monthly_return_pct:.6f}'}</td></tr>" for m in monthly_df.sort_values(['ticker','period']).itertuples(index=False))}
        </tbody>
      </table>
    </div>
  </div>

  <div class="footer">Built from the provided DuckDB SQL result. All returned rows are included in the HTML tables.</div>
</div>

<script>
const dailySeries = {json.dumps(to_js_points_date(avg_daily, 'period', 'price'))};
const monthlySeries = {json.dumps(to_js_points_cat(avg_monthly, 'period', 'monthly_return_pct'))};

function drawLineChart(canvasId, points, color, yFmt, zeroLine=false) {{
  const canvas = document.getElementById(canvasId);
  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.getBoundingClientRect();
  canvas.width = rect.width * dpr;
  canvas.height = rect.height * dpr;
  const ctx = canvas.getContext('2d');
  ctx.scale(dpr, dpr);
  const w = rect.width, h = rect.height;
  const m = {{top: 20, right: 20, bottom: 40, left: 56}};
  ctx.clearRect(0,0,w,h);
  const vals = points.map(p => p.y).filter(v => v !== null && !isNaN(v));
  if (!vals.length) return;
  let min = Math.min(...vals), max = Math.max(...vals);
  if (min === max) {{ min -= 1; max += 1; }}
  const xStep = points.length > 1 ? (w - m.left - m.right) / (points.length - 1) : 0;
  const y = v => m.top + (max - v) * (h - m.top - m.bottom) / (max - min);
  const x = i => m.left + i * xStep;

  ctx.strokeStyle = '#cbd5e1'; ctx.lineWidth = 1;
  for (let i=0;i<5;i++) {{
    const val = min + (max-min)*i/4;
    const yy = y(val);
    ctx.beginPath(); ctx.moveTo(m.left, yy); ctx.lineTo(w-m.right, yy); ctx.stroke();
    ctx.fillStyle = '#64748b'; ctx.font = '12px Arial'; ctx.fillText(yFmt(val), 6, yy+4);
  }}
  if (zeroLine && min < 0 && max > 0) {{
    const zy = y(0);
    ctx.strokeStyle = '#94a3b8'; ctx.setLineDash([5,5]); ctx.beginPath(); ctx.moveTo(m.left, zy); ctx.lineTo(w-m.right, zy); ctx.stroke(); ctx.setLineDash([]);
  }}

  ctx.strokeStyle = color; ctx.lineWidth = 2.2; ctx.beginPath();
  points.forEach((p,i) => {{ if (p.y === null || isNaN(p.y)) return; const xx=x(i), yy=y(p.y); if (i===0) ctx.moveTo(xx,yy); else ctx.lineTo(xx,yy); }});
  ctx.stroke();

  ctx.fillStyle = color;
  points.forEach((p,i) => {{ if (p.y === null || isNaN(p.y)) return; const xx=x(i), yy=y(p.y); ctx.beginPath(); ctx.arc(xx,yy,2.5,0,Math.PI*2); ctx.fill(); }});

  ctx.fillStyle = '#64748b'; ctx.font = '11px Arial';
  const tickCount = Math.min(6, points.length);
  for (let i=0;i<tickCount;i++) {{
    const idx = Math.round(i*(points.length-1)/Math.max(tickCount-1,1));
    const label = points[idx].x;
    ctx.save(); ctx.translate(x(idx), h-8); ctx.rotate(-0.45); ctx.fillText(label, 0, 0); ctx.restore();
  }}
}}

function populateTickerFilters() {{
  const tickers = Array.from(new Set(Array.from(document.querySelectorAll('#dailyTable tbody tr td:nth-child(2)')).map(td => td.textContent))).sort();
  ['dailyTickerFilter', 'monthlyTickerFilter'].forEach(id => {{
    const sel = document.getElementById(id);
    tickers.forEach(t => {{ const o = document.createElement('option'); o.value=t; o.textContent=t; sel.appendChild(o); }});
  }});
}}

function filterTable(tableId, searchId, filterId) {{
  const q = document.getElementById(searchId).value.toLowerCase();
  const ticker = document.getElementById(filterId).value;
  document.querySelectorAll(`#${{tableId}} tbody tr`).forEach(tr => {{
    const text = tr.textContent.toLowerCase();
    const t = tr.children[1].textContent;
    tr.style.display = (text.includes(q) && (!ticker || t === ticker)) ? '' : 'none';
  }});
}}

function enableSort(tableId) {{
  const table = document.getElementById(tableId);
  const headers = table.querySelectorAll('thead th');
  headers.forEach((th, idx) => {{
    let asc = true;
    th.style.cursor = 'pointer';
    th.addEventListener('click', () => {{
      const rows = Array.from(table.querySelectorAll('tbody tr'));
      rows.sort((a,b) => {{
        const av = a.children[idx].textContent.trim();
        const bv = b.children[idx].textContent.trim();
        const an = parseFloat(av), bn = parseFloat(bv);
        let cmp;
        if (!isNaN(an) && !isNaN(bn)) cmp = an - bn;
        else cmp = av.localeCompare(bv);
        return asc ? cmp : -cmp;
      }});
      asc = !asc;
      const tbody = table.querySelector('tbody');
      rows.forEach(r => tbody.appendChild(r));
    }});
  }});
}}

document.querySelectorAll('.tab-btn').forEach(btn => btn.addEventListener('click', () => {{
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
  btn.classList.add('active');
  document.getElementById(btn.dataset.tab).classList.add('active');
}}));

['dailySearch','dailyTickerFilter'].forEach(id => document.getElementById(id).addEventListener('input', () => filterTable('dailyTable','dailySearch','dailyTickerFilter')));
['monthlySearch','monthlyTickerFilter'].forEach(id => document.getElementById(id).addEventListener('input', () => filterTable('monthlyTable','monthlySearch','monthlyTickerFilter')));

populateTickerFilters();
enableSort('dailyTable');
enableSort('monthlyTable');
drawLineChart('dailyChart', dailySeries, '#2563eb', v => '$' + v.toFixed(2));
drawLineChart('monthlyChart', monthlySeries, '#16a34a', v => v.toFixed(2) + '%', true);
window.addEventListener('resize', () => {{ drawLineChart('dailyChart', dailySeries, '#2563eb', v => '$' + v.toFixed(2)); drawLineChart('monthlyChart', monthlySeries, '#16a34a', v => v.toFixed(2) + '%', true); }});
</script>
</body>
</html>'''

out = Path('./output')
out.mkdir(exist_ok=True)
filename = out / f"financial_services_2018_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
filename.write_text(html, encoding='utf-8')
print(json.dumps({
    'html_path': './' + filename.as_posix().lstrip('./'),
    'row_count': int(len(df)),
    'daily_rows': daily_rows,
    'monthly_rows': monthly_rows,
    'exists': filename.exists()
}))