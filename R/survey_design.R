library(survey)
options(survey.lonely.psu = "fail", survey.adjust.domain.lonely = FALSE, warn = 1)

design_stats <- function(design) {
  v <- design$variables
  counts <- table(unique(v[c("strata", "psu")])$strata)
  c(n = nrow(v), psus = sum(counts), strata = length(counts),
    df = degf(design), singleton_strata = sum(counts == 1))
}

make_design <- function(data, weight) {
  w <- data[[weight]]
  stopifnot(!anyDuplicated(data$participant_id), !anyNA(data$participant_id),
            all(is.finite(w)), all(w >= 0))
  eligible <- data[w > 0, ]
  for (x in eligible[c("strata", "psu")]) {
    stopifnot(all(is.finite(x)), all(x > 0), all(x == floor(x)))
  }
  design <- svydesign(ids = ~psu, strata = ~strata, weights = reformulate(weight),
                      nest = TRUE, data = eligible)
  stats <- design_stats(design)
  if (stats["singleton_strata"] > 0) stop("Lonely PSU in full design")
  stopifnot(stats["df"] == stats["psus"] - stats["strata"])
  attr(design, "weight_name") <- weight
  design
}

build_designs <- function(data) {
  list(Interview = make_design(data, "interview_weight"),
       MEC = make_design(data, "exam_weight"))
}
