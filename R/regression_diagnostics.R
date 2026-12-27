# A strictly positive balance on signed design rows rules out a separating direction.
separation_check <- function(x, y, fitted, w) {
  signed <- x * (2*y - 1)
  mass <- w * abs(y - fitted)
  if (any(mass <= 0)) return(FALSE)
  balanced <- qr.resid(qr(signed), mass)
  all(balanced > 1e-12 * max(balanced)) &&
    max(abs(crossprod(signed, balanced))) < 1e-9 * sum(balanced)
}

diagnose <- function(fit, design, name) {
  x <- model.matrix(fit)
  y <- fit$y
  w <- weights(design)
  s <- design_stats(design)
  stopifnot(length(y) == nrow(x), length(w) == length(y))
  full_rank <- qr(x)$rank == ncol(x) && fit$rank == ncol(x)
  if (!full_rank || !fit$converged) stop(name, ": rank or convergence failure. Inference withheld.")
  certified <- separation_check(x, y, fitted(fit), w)
  if (!certified) stop(name, ": separation cannot be excluded. Inference withheld.")
  predictors <- model.frame(fit)[-1]
  categorical <- names(predictors)[vapply(predictors, is.factor, logical(1))]
  cells <- do.call(rbind, lapply(categorical, function(nm) {
    counts <- table(predictors[[nm]], factor(y, levels = 0:1))
    data.frame(variable = nm, level = rownames(counts), no = counts[,1], yes = counts[,2],
               row.names = NULL)
  }))
  # Design-weighted predictor correlations, excluding the intercept.
  r <- cov.wt(x[, -1, drop = FALSE], wt = w, cor = TRUE)$cor
  vif <- max(diag(solve(r)))
  condition <- sqrt(kappa(r, exact = TRUE))
  warnings <- character()
  df <- df.residual(fit)
  stopifnot(df == s["df"] - fit$rank + 1)
  if (df <= 0) stop(name, ": no residual degrees of freedom")
  if (df < 5) warnings <- c(warnings, "Very low residual df: fragile inference")
  if (s["singleton_strata"]) warnings <- c(warnings, "Domain singleton PSU")
  if (min(cells$yes, cells$no) < 10) warnings <- c(warnings, "Sparse marginal cell")
  if (vif > 5 || condition > 30) warnings <- c(warnings, "Possible collinearity")
  if (any(abs(coef(fit)) > 10 | sqrt(diag(vcov(fit))) > 5))
    warnings <- c(warnings, "Extreme coefficient or SE")
  list(cells = cells, warnings = warnings,
       metrics = data.frame(fit = name, rank = fit$rank, columns = ncol(x),
                            min_cell = min(cells$yes, cells$no), max_vif = vif,
                            condition_index = condition, max_abs_beta = max(abs(coef(fit))),
                            max_se = max(sqrt(diag(vcov(fit)))), separation_excluded = certified,
                            psus = s["psus"], strata = s["strata"], row.names = NULL))
}
