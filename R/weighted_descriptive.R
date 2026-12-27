source("R/survey_design.R")

estimate_domain <- function(full, adults, spec, data, group_mask) {
  v <- adults$variables
  in_group <- v$participant_id %in% data$participant_id[group_mask]
  pregnant <- spec$bmi & v$known_pregnancy %in% 1
  y <- v[[spec$outcome]]
  missing <- is.na(y)
  valid <- in_group & !pregnant & !missing
  domain <- subset(adults, valid)
  stats <- design_stats(domain)
  df <- unname(stats["df"])
  n <- sum(valid)
  stopifnot(n > 1, df > 0, stats["n"] == n)
  prop <- spec$type == "proportion"
  events <- if (prop) sum(y[valid]) else NA_integer_
  notes <- character()
  if (stats["singleton_strata"] > 0) {
    notes <- c(notes, "Single contributing PSU in a domain stratum")
  }
  if (df < 8) notes <- c(notes, "Low domain df")
  if (n < 30) notes <- c(notes, "Small sample")
  if (prop && min(events, n - events) < 10) notes <- c(notes, "Sparse events or non-events")
  f <- reformulate(spec$outcome)
  fit <- withCallingHandlers({
    if (prop) svyciprop(f, domain, method = "xlogit", level = 0.95, df = df)
    else svymean(f, domain)
  }, warning = function(w) notes <<- c(notes, conditionMessage(w)))
  point <- as.numeric(coef(fit))
  se <- as.numeric(SE(fit))
  ci <- as.numeric(if (prop) confint(fit) else confint(fit, df = df))
  if (se > 0.3 * abs(point)) notes <- c(notes, "Relative SE above 30%")
  if (prop && diff(ci) > 0.30) notes <- c(notes, "CI width above 30 percentage points")
  stopifnot(all(is.finite(c(point, se, ci))), se >= 0, ci[1] <= point, point <= ci[2])
  if (prop) stopifnot(ci[1] >= 0, ci[2] <= 1)
  if (length(notes)) warning(spec$name, " / ", spec$group, ": ", paste(notes, collapse = " | "))
  target <- paste("Adults aged 20+", if (spec$group != "All") spec$group else "",
                  if (spec$bmi) "excluding known pregnancy" else "")
  nonresponse <- if (spec$outcome == "diagnosed_diabetes") {
    sum(in_group & !pregnant & v$diabetes_status %in% c(3, 7, 9))
  } else 0
  data.frame(analysis = spec$name, group = spec$group, target_population = trimws(target),
             design = spec$design, weight = attr(full, "weight_name"),
             type = spec$type, group_n = sum(group_mask),
             weight_excluded = sum(group_mask) - sum(in_group),
             pregnancy_excluded = sum(in_group & pregnant),
             missing = sum(in_group & !pregnant & missing) - nonresponse,
             excluded_codes = nonresponse,
             excluded = sum(group_mask) - n, valid_n = n, events = events,
             unweighted = mean(y[valid]), weighted = point, se = se,
             lower = ci[1], upper = ci[2], df = df, psus = stats["psus"],
             strata = stats["strata"], singleton_strata = stats["singleton_strata"],
             method = if (prop) "xlogit-t" else "Taylor-t",
             warnings = if (length(notes)) paste(notes, collapse = " | ") else "None",
             row.names = NULL)
}

run_analysis <- function(folder) {
  data <- read.csv(file.path(folder, "sample.csv"), na.strings = c("", "NA"))
  data$high_hba1c <- as.integer(data$hba1c >= 6.5)
  designs <- build_designs(data)
  adults <- lapply(designs, function(d) subset(d, age >= 20))
  audit <- rbind(do.call(rbind, lapply(designs, design_stats)),
                 do.call(rbind, lapply(adults, design_stats)))
  write.csv(data.frame(design = rep(names(designs), 2), stage = rep(c("Full", "Adult"), each = 2), audit),
            file.path(folder, "designs.csv"), row.names = FALSE)
  specs <- jsonlite::fromJSON(file.path(folder, "specs.json"))
  rows <- lapply(seq_len(nrow(specs)), function(i) {
    s <- specs[i, ]
    mask <- data$age >= 20
    if (s$field != "") mask <- mask & data[[s$field]] %in% s$value
    estimate_domain(designs[[s$design]], adults[[s$design]], s, data, mask)
  })
  results <- do.call(rbind, rows)
  write.csv(results, file.path(folder, "results.csv"), row.names = FALSE, na = "")
  invisible(results)
}

if (sys.nframe() == 0) run_analysis(commandArgs(trailingOnly = TRUE)[1])
