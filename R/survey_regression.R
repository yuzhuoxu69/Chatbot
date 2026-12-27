source("R/survey_design.R")
source("R/regression_diagnostics.R")

prepare <- function() {
  path <- tempfile(fileext = ".csv")
  on.exit(unlink(path))
  stopifnot(system2(".venv/bin/python", c("src/export_regression.py", shQuote(path))) == 0)
  d <- read.csv(path, na.strings = c("", "NA"))
  d$check_primary <- as.logical(d$check_primary)
  d$check_full <- as.logical(d$check_full)
  stopifnot(nrow(d) == 9254, all(na.omit(d$education) %in% c(1:5,7,9)),
            all(d$race_ethnicity %in% c(1:4,6,7)), all(d$sex %in% 1:2),
            max(d$age) == 80, max(d$poverty_income_ratio, na.rm = TRUE) == 5)
  for (nm in c("sex", "race_ethnicity", "education", "obesity"))
    d[[paste0(nm, "_raw")]] <- d[[nm]]
  d$obesity <- factor(d$obesity, levels = 0:1, labels = c("BMI <30", "BMI >=30"))
  d$age_per_10_years <- d$age / 10
  d$sex <- factor(d$sex, 1:2, c("Male", "Female"))
  d$race_ethnicity <- factor(d$race_ethnicity, c(3,1,2,4,6,7),
    c("Non-Hispanic White","Mexican American","Other Hispanic","Non-Hispanic Black",
      "Non-Hispanic Asian","Other or multiracial"))
  d$education <- factor(d$education, 5:1, c("College graduate or above","Some college or AA",
    "High school or GED","Grades 9-11 or no diploma","Below grade 9"))
  stopifnot(all(is.na(d$education) == (is.na(d$education_raw) | d$education_raw %in% c(7,9))))
  mec <- make_design(d, "exam_weight")
  adults <- subset(mec, age >= 20)
  eligible <- subset(adults, !(known_pregnancy %in% 1))
  measured <- subset(eligible, is.finite(bmi) & !is.na(obesity))
  base <- subset(measured, !is.na(diagnosed_diabetes))
  v <- base$variables
  stopifnot(setequal(v$participant_id, d$participant_id[d$check_primary]),
            max(abs(weights(base) / v$exam_weight - 1)) < 1e-12, !anyDuplicated(v$participant_id),
            all(v$diagnosed_diabetes == (v$diabetes_status == 1)),
            all(v$obesity_raw == (v$bmi >= 30)), all(v$exam_weight > 0))
  counts <- c(nrow(d), nrow(mec), nrow(adults), nrow(eligible), nrow(measured), nrow(base))
  list(base = base, flow = data.frame(stage = c("All ages","Positive MEC weight","Age 20+",
    "No known pregnancy","Valid BMI and obesity","Binary self-report"), remaining = counts,
    removed = c(0, -diff(counts))))
}

models <- list(
  diagnosed_diabetes ~ obesity,
  diagnosed_diabetes ~ obesity + age_per_10_years + sex,
  diagnosed_diabetes ~ obesity + age_per_10_years + sex + race_ethnicity + education + poverty_income_ratio
)

fit_model <- function(base, i, common = FALSE) {
  f <- models[[i]]
  mask <- complete.cases(base$variables[all.vars(if (common) models[[3]] else f)])
  domain <- subset(base, mask)
  v <- domain$variables
  stopifnot(all(mask == (if (common || i == 3) base$variables$check_full else base$variables$check_primary)))
  label <- paste("Model", i)
  sample <- if (common) "Common" else "Original"
  notes <- character()
  fit <- withCallingHandlers(
    svyglm(f, design = domain, family = quasibinomial(link = "logit"), na.action = na.fail),
    warning = function(w) notes <<- c(notes, conditionMessage(w)))
  diag <- diagnose(fit, domain, paste(label, sample))
  notes <- c(notes, diag$warnings)
  if (length(notes)) warning(label, ": ", paste(notes, collapse = " | "))
  df <- df.residual(fit)
  beta <- coef(fit)
  se <- sqrt(diag(vcov(fit)))
  delta <- qt(.975, df)*se
  p <- 2*pt(-abs(beta/se), df)
  stopifnot(all.equal(unname(p), unname(summary(fit, df.resid = df)$coefficients[,4]),
                      tolerance = 1e-10) == TRUE,
            all(is.finite(beta)), all(is.finite(se)), all(se > 0),
            all(p >= 0 & p <= 1), nobs(fit) == nrow(v))
  mm <- model.matrix(fit)
  idx <- attr(mm, "assign")
  terms <- c("Intercept", attr(terms(f), "term.labels"))[idx+1]
  refs <- vapply(terms, function(nm) if (is.factor(v[[nm]])) levels(v[[nm]])[1] else "", "")
  for (nm in intersect(terms, c("obesity","sex","race_ethnicity","education"))) {
    codes <- c(obesity = 0, sex = 1, race_ethnicity = 3, education = 5)
    stopifnot(all((rowSums(mm[,terms == nm,drop=FALSE] != 0) == 0) ==
                    (v[[paste0(nm,"_raw")]] == codes[nm])))
  }
  out <- data.frame(model = label, sample = sample, n = nrow(v), events = sum(v$diagnosed_diabetes),
    excluded_from_adults = 5569 - nrow(v), excluded_from_base = nrow(base) - nrow(v),
    design_df = degf(domain), residual_df = df, term = terms, coefficient = names(beta),
    reference = refs, beta = beta, se = se, OR = exp(beta), lower = exp(beta-delta),
    upper = exp(beta+delta), p = p, converged = fit$converged,
    warnings = if (length(notes)) paste(notes, collapse = " | ") else "None", row.names = NULL)
  stopifnot(all(out$lower > 0 & out$lower <= out$OR & out$OR <= out$upper & is.finite(out$upper)))
  joint <- if (i == 3) do.call(rbind, lapply(c("race_ethnicity","education"), function(nm) {
    test <- regTermTest(fit, reformulate(nm), method = "Wald", df = df)
    data.frame(term = nm, F_statistic = as.numeric(test$Ftest), numerator_df = test$df,
               denominator_df = test$ddf, p = as.numeric(test$p))
  }))
  list(results = out, metrics = diag$metrics, cells = diag$cells, joint = joint,
       ids = v$participant_id)
}

forest <- function(x) {
  png("docs/figures/obesity_forest_plot.png", width = 10, height = 5.1, units = "in",
      res = 360, pointsize = 12, bg = "white", type = "quartz")
  on.exit(dev.off())
  ink <- "#132E42"
  muted <- "#465D6C"
  accent <- "#086F71"
  gold <- "#99500B"
  par(mar = rep(0,4), family = "Helvetica", xaxs = "i", yaxs = "i", fg = ink, col = ink)
  plot.new()
  plot.window(xlim = c(0,100), ylim = c(0,100))
  label <- function(x,y,s,size=1,color=ink,bold=FALSE,align=0)
    text(x,y,s,cex=size,col=color,font=if (bold) 2 else 1,adj=c(align,.5))
  label(4,93,"Obesity and self-reported diabetes",1.48,ink,TRUE)
  label(4,86,"NHANES 2017–2018   /   Adults aged 20+   /   Survey-weighted logistic regression",.92,muted)
  label(4,76,"Model",.94,ink,TRUE)
  label(34,76,"N",.94,ink,TRUE,1)
  label(96,76,"Odds ratio (95% CI)",.94,ink,TRUE,1)
  segments(4,72,96,72,col="#ADBDC6")
  scale_x <- function(z) 38 + 36 * log(z/.8)/log(8)
  ticks <- c(1,1.5,2,3,4,6)
  segments(scale_x(ticks),28,scale_x(ticks),72,col="#E4EAED")
  segments(scale_x(1),28,scale_x(1),72,lty=2,lwd=1.6,col=muted)
  for (i in 1:3) {
    y <- c(64,50,36)[i]
    color <- if(i==3) gold else accent
    label(4,y+2.3,x$model[i],1,ink,TRUE)
    label(4,y-2.5,c("Unadjusted","Age and sex","Full adjustment*")[i],.88,color)
    label(34,y,format(x$n[i],big.mark=","),.96,ink,FALSE,1)
    ends <- scale_x(c(x$lower[i],x$upper[i]))
    segments(ends[1],y,ends[2],y,col=color,lwd=2.2)
    segments(ends,y-1,ends,y+1,col=color,lwd=1.6)
    points(scale_x(x$OR[i]),y,pch=if(i==3) 23 else 22,bg=color,col=color,cex=1.35)
    label(96,y,sprintf("%.2f  (%.2f–%.2f)",x$OR[i],x$lower[i],x$upper[i]),1,color,TRUE,1)
  }
  segments(38,28,74,28,col=muted)
  for (z in ticks) label(scale_x(z),24,as.character(z),.82,muted,FALSE,.5)
  label(56,18,"Odds ratio (log scale)",.92,ink,TRUE,.5)
  label(4,10,"* Model 3 adds race/ethnicity, education and income-to-poverty ratio. Only 2 residual df. Interpret cautiously.",.81,gold)
  label(4,5,"BMI ≥30 vs <30 kg/m². Lines show 95% t-based Wald intervals. Known pregnancies excluded.",.81,muted)
}

md <- function(x) {
  line <- function(v) paste0("| ",paste(gsub("|","/",v,fixed=TRUE),collapse=" | ")," |")
  paste(c(line(names(x)),line(rep("---",ncol(x))),apply(x,1,line)),collapse="\n")
}

publish <- function(a, fits) {
  data <- do.call(rbind, lapply(fits, function(x) x$results))
  stats <- do.call(rbind, lapply(fits, function(x) x$metrics))
  stopifnot(identical(fits[[3]]$ids, fits[[4]]$ids), identical(fits[[3]]$ids, fits[[5]]$ids))
  main <- subset(data, term == "obesity" & sample == "Original")
  sens <- subset(data, term == "obesity")
  shared <- main[3,]
  shared$sample <- "Common"
  sens <- rbind(sens, shared)
  sens <- sens[order(sens$model, -as.integer(sens$sample == "Original")),]
  write.csv(data, "docs/regression_results.csv", row.names = FALSE)
  write.csv(sens, "docs/sensitivity_analysis.csv", row.names = FALSE)
  forest(main)
  short <- sens[c("model","sample","n","events","residual_df","OR","lower","upper","p")]
  short[6:9] <- lapply(short[6:9], signif, 5)
  v <- a$base$variables
  inc <- is.na(v$poverty_income_ratio)
  edu <- is.na(v$education)
  loss <- sum(inc | edu)
  stopifnot(nrow(v)-loss == main$n[3], main$n[1] == main$n[2],
            all(main$design_df == 15), main$residual_df[3] == 2)
  joint <- fits[[3]]$joint
  report <- c(
    "# Obesity and self-reported diabetes in US adults",
    "NHANES 2017–2018 | Cross-sectional survey-weighted analysis",
    sprintf("Among %d complete cases, the fully adjusted odds ratio for BMI ≥30 versus <30 kg/m² was %.2f (95%% CI %.2f–%.2f, p = %.4f). The association was positive in all three models. Model 3 has only two residual degrees of freedom, making its interval and p-value particularly sensitive to the variance estimate.",
      main$n[3],main$OR[3],main$lower[3],main$upper[3],main$p[3]),
    "![Obesity odds ratios by model](figures/obesity_forest_plot.png)",
    "## Study population", md(a$flow),
    "The full positive-weight MEC design precedes every subset. A total of 304 of 5,569 adults lacked positive MEC weight. Unknown or unavailable pregnancy status remains eligible. Self-report is Yes (DIQ010 1) versus No (2). Borderline, refusal, unknown and missing responses contribute to neither group. HbA1c plays no role.",
    "## Models and common-sample sensitivity",md(short),
    "Model 1 includes obesity alone. Model 2 adds age per decade and sex. Model 3 adds race/ethnicity, education and the income-to-poverty ratio per unit. Reference categories are BMI <30, male, non-Hispanic White and college graduate or above. Age and income ratio enter linearly on the log-odds scale. Released values are capped at 80 years and 5.0 respectively.",
    sprintf("Model 3 loses %d participants (%d events). Income is missing for %d, education is unavailable for %d (refusal or unknown), and %d lack both. No observations were imputed. Models 1 and 2 were refitted on exactly the Model 3 IDs. The common Model 3 row repeats the original fit.",
      loss,main$events[1]-main$events[3],sum(inc),sum(edu),sum(inc & edu)),
    sprintf("Restricting to complete cases changes the Model 1 OR from %.3f to %.3f and Model 2 from %.3f to %.3f. Within those same people, adding race/ethnicity, education and income changes the OR from %.3f to %.3f. Changes can reflect selection, confounding and non-collapsibility of odds ratios. Complete-case selection can introduce bias.",
      sens$OR[1],sens$OR[2],sens$OR[3],sens$OR[4],sens$OR[4],sens$OR[5]),
    "## Joint survey Wald tests in Model 3",md(joint),
    "Neither joint test crosses the nominal 0.05 threshold. Two denominator degrees of freedom limit precision. These results do not establish absence of association.",
    "## Inference and limits",
    "R survey::svyglm used a quasibinomial logit link and Taylor-linearized design covariance with nested masked PSUs, strata and two-year examination weights. All coefficient tests use two-sided t tails and 95% Wald intervals exp(beta ± t(.975, df) × SE). Residual df equals domain design df minus the number of slopes. Joint regTermTest Wald F tests use the same denominator df. The intercept exponentiates to baseline odds, not a contrast. No multiplicity adjustment was applied.",
    "The 13 slopes in Model 3 consume 13 of 15 design df. Treat it as fragile. Model 2 offers a more precise demographic comparison but omits socioeconomic adjustment. A future prespecified reduced specification could retain obesity, age, sex, income ratio and a college-degree indicator, with explicit assessment of residual confounding. No reduced model was substituted.",
    "Self-reported diabetes may be misclassified. The study estimates odds ratios, not risk ratios. Timing and causality cannot be inferred from this cross-section.",
    "[All coefficients](regression_results.csv) · [Sensitivity](sensitivity_analysis.csv) · [Diagnostics](regression_validation.md)",
    "CDC codebooks used for coding and upper limits [Demographics](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DEMO_J.htm) and [Diabetes](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DIQ_J.htm).")
  validation <- c("# Regression validation", "## Study population",md(a$flow),
    "Python checks the view against raw DIQ010, BMXBMI, RIDEXPRG and survey fields through a read-only connection. Independent raw-code ID masks agree with every R model domain. IDs are unique. Three models use their own complete cases, with two further common-sample refits. The CSV counts exclusions from all 5,569 adults and separately from the eligible binary-outcome sample.",
    "The model matrix was checked against raw reference codes 0, 1, 3 and 5 for obesity, sex, race/ethnicity and education. Education 7 and 9 are missing only in the analytical factor. Sampling weights agree with exam_weight to relative tolerance 1e-12. All models converged and passed finite coefficient, positive SE, interval, p-value and residual df checks. Two-sided p-values match summary.svyglm.",
    "## Diagnostic screens",md(stats),
    "All fitted matrices have full column rank. For each design matrix X, a positive vector was constructed orthogonal to diag(2y−1)X by projecting weighted absolute residuals onto the orthogonal complement of the signed columns. Positive balance rules out complete or quasi-separation up to numerical tolerance. The maximum absolute balance error was required to be below 1e-9 times total mass.",
    "Minimum cell counts are unweighted outcome counts within marginal factor levels. Counts below 10 are flagged. This screen cannot detect every sparse interaction. The largest dummy-column VIF and condition index use the survey-weighted correlation matrix without the intercept. Thresholds of 5 and 30 respectively are screening heuristics, not survey tests. Coefficient magnitude above 10 or SE above 5 prompts review.",
    "All fits retain 30 nested PSUs and 15 strata. The full model is flagged for residual df below 5. A successful fit does not resolve low design information. Nonpositive df, rank failure, unresolved separation or convergence failure halts inference. There is no ordinary GLM or normal fallback.",
    "## Model 3 marginal counts",md(fits[[3]]$cells),
    "## Reproduction",
    "Run `Rscript R/survey_regression.R` at the project root. The script invokes the local Python virtual environment, uses a temporary CSV and writes only Phase 4B outputs. Machine-readable CSV files include unrounded coefficient and exposure results.")
  writeLines(paste(report,collapse="\n\n"),"docs/regression_report.md")
  writeLines(paste(validation,collapse="\n\n"),"docs/regression_validation.md")
  print(short)
}

run_regression <- function() {
  a <- prepare()
  fits <- c(lapply(1:3, function(i) fit_model(a$base,i)),
            lapply(1:2, function(i) fit_model(a$base,i,TRUE)))
  publish(a,fits)
  invisible(fits)
}
if (sys.nframe() == 0) run_regression()
