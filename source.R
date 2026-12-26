url <- "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
download.file(url,"rates.zip",mode="wb")
d <- read.csv(unz("rates.zip","eurofxref-hist.csv"),na.strings=c("N/A",""))
d <- d[d$Date>="2015-01-01" & d$Date<="2025-12-31",c("Date","USD","GBP","CHF","JPY","CAD","AUD")]
d <- d[order(d$Date),]
stopifnot(!anyDuplicated(d$Date),all(complete.cases(d)),all(d[-1]>0),nrow(d)>2700)
dir.create("data",showWarnings=FALSE)
for(y in 2015:2025) write.csv(d[substr(d$Date,1,4)==y,],paste0("data/",y,".csv"),row.names=FALSE)
