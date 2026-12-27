# Internal adapter. Only predefined routines may run. Keep stdout for JSON.
request <- jsonlite::fromJSON(paste(readLines("stdin", warn = FALSE), collapse = ""))
notes <- character()
rows <- withCallingHandlers({
  if (identical(request$operation, "survey")) {
    source("R/weighted_descriptive.R")
    run_analysis(request$folder)
  } else if (identical(request$operation, "regression")) {
    source("R/survey_regression.R")
    a <- prepare()
    fits <- c(lapply(1:3, function(i) fit_model(a$base, i)),
              lapply(1:2, function(i) fit_model(a$base, i, TRUE)))
    do.call(rbind, lapply(fits, function(x) x$results))
  } else stop("Unsupported operation")
}, warning = function(w) notes <<- c(notes, conditionMessage(w)))
cat(jsonlite::toJSON(list(rows = rows, warnings = notes), digits = NA, na = "null",
                     dataframe = "rows", rownames = FALSE))
