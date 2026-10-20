import automatization.empython.CreateReport.NC.StatusReportNC.functions as fc
import automatization.empython.CreateReport.NC.StatusReportNC.funcOption as fo

fo.checkOperaOpen()
fc.gotTourlWithOperaOpen('https://netcredbrasil.atlassian.net/issues/?filter=10021')
fc.moveFile()
