# What the common R loaders do with four planted values. Run through run_tests.py, inside the sandbox.
suppressMessages({library(readr); library(data.table)})
writeLines('name,country,zip,amount\nShikongo,NA,94107,250.00\nNA,KR,02139,"1234,50"\nNULL,US,94107,"1.234,50"\nNa,KR,16419,250.00', "t.csv")
show <- function(label, d) { cat("\n==", label, "\n"); d <- as.data.frame(d); for (i in seq_len(ncol(d))) cat(names(d)[i], "[", class(d[[i]]), "]", paste(ifelse(is.na(d[[i]]), "<missing>", as.character(d[[i]])), collapse=" | "), "\n") }
show("base read.csv", read.csv("t.csv"))
show("base read.csv colClasses=character", read.csv("t.csv", colClasses="character"))
show("readr read_csv guess", read_csv("t.csv", show_col_types=FALSE))
show("readr all character", read_csv("t.csv", col_types=cols(.default="c")))
show("data.table fread colClasses=character", fread("t.csv", colClasses="character"))
