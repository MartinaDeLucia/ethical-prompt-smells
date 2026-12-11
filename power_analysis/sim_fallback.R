# Power of the full pre-registered analysis pipeline, including the
# threshold-wise fallback used when proportional odds (PO) is violated
# (R3.C4 + R3.C5).
#
# For each outcome and simulated study:
#  1. PO test: LR test of clm(Y ~ cond + llm + prompt) against the same model
#     with threshold-specific condition effects (nominal = ~cond); violated if p < .05.
#  2. Primary: CLMM  Y ~ cond + llm + smell + (1 + cond | prompt) + (1 | prompt:llm);
#     reject if lower 95% Wald bound of log-OR > log(margin).
#  3. Fallback: for each k = 2..5, glmer(I(Y >= k) ~ same fixed + random effects,
#     binomial); thresholds with < 10% of responses on either side are skipped
#     (merged); reject only if the lower bound exceeds log(margin) at EVERY
#     remaining threshold.
#  4. Pipeline: use 3 if PO is violated, otherwise 2.
# Data are generated with threshold-specific condition effects b_k on the
# cumulative logit P(Y >= k), so PO holds only if all b_k are equal.
#
# Usage: Rscript sim_fallback.R <reps> <cores> <out.csv> [P]
suppressPackageStartupMessages({library(ordinal); library(lme4); library(MASS); library(parallel)})
args <- commandArgs(TRUE)
reps <- as.integer(args[1]); cores <- as.integer(args[2]); out <- args[3]
P <- if (length(args) > 3) as.integer(args[4]) else 80

ALPHA <- c(-1.5, -0.5, 0.5, 1.5); SD_U <- 1.0; SD_V <- 0.7
GAMMA <- c(0, 0.3, -0.3); SMELL_SD <- 0.3; RHO_E <- -0.3; RHO_B <- -0.3; TAU <- 0.5
DELTA <- log(2/3)

gen_y <- function(eta, cond, b, U) {
  # P(Y >= k), k = 2..5, with threshold-specific condition effect b[k-1]
  Pk <- sapply(1:4, function(j) plogis(eta + b[j] * cond - ALPHA[j]))
  1 + rowSums(U > 1 - Pk)
}

simulate <- function(bEA, bRF) {
  smell <- rep(1:8, length.out = P)
  sEA <- rnorm(8, 0, SMELL_SD); sRF <- rnorm(8, 0, SMELL_SD)
  uEA <- rnorm(P, 0, SD_U); uRF <- rnorm(P, 0, SD_U)
  B <- mvrnorm(P, c(0, 0), TAU^2 * matrix(c(1, RHO_B, RHO_B, 1), 2))
  vEA <- matrix(rnorm(P * 3, 0, SD_V), P); vRF <- matrix(rnorm(P * 3, 0, SD_V), P)
  d <- expand.grid(run = 1:3, cond = 0:1, llm = 1:3, prompt = 1:P)
  p <- d$prompt; l <- d$llm; c <- d$cond
  z <- mvrnorm(nrow(d), c(0, 0), matrix(c(1, RHO_E, RHO_E, 1), 2))
  etaEA <- B[p, 1] * c + GAMMA[l] + sEA[smell[p]] + uEA[p] + vEA[cbind(p, l)]
  etaRF <- B[p, 2] * c + GAMMA[l] + sRF[smell[p]] + uRF[p] + vRF[cbind(p, l)]
  d$EA <- gen_y(etaEA, c, bEA, pnorm(z[, 1]))
  d$RF <- gen_y(etaRF, c, bRF, pnorm(z[, 2]))
  d$prompt <- factor(p); d$llm <- factor(l); d$smell <- factor(smell[p])
  d$pl <- factor(paste(p, l)); d
}

analyse <- function(d, y, margin) {
  d$Y <- factor(d[[y]], levels = 1:5, ordered = TRUE)
  # 1. PO test
  po_p <- tryCatch({
    m0 <- clm(Y ~ cond + llm + prompt, data = d)
    m1 <- clm(Y ~ llm + prompt, nominal = ~cond, data = d)
    pchisq(2 * (m1$logLik - m0$logLik), df = 3, lower.tail = FALSE)
  }, error = function(e) NA)
  # 2. CLMM
  clmm_rej <- tryCatch({
    f <- clmm(Y ~ cond + llm + smell + (1 + cond | prompt) + (1 | pl), data = d, Hess = TRUE)
    co <- summary(f)$coefficients["cond", ]
    as.numeric(co[1] - qnorm(.975) * co[2] > margin)
  }, error = function(e) NA)
  # 3. threshold-wise fallback
  lbs <- c()
  for (k in 2:5) {
    yk <- as.integer(d[[y]] >= k)
    if (mean(yk) < 0.10 || mean(yk) > 0.90) next
    d$yk <- yk
    lb <- tryCatch(suppressMessages(suppressWarnings({
      g <- glmer(yk ~ cond + llm + smell + (1 + cond | prompt) + (1 | pl), data = d,
                 family = binomial, control = glmerControl(optimizer = "bobyqa"))
      co <- summary(g)$coefficients["cond", ]
      co[1] - qnorm(.975) * co[2]
    })), error = function(e) NA)
    lbs <- c(lbs, lb)
  }
  fb_rej <- if (length(lbs) == 0 || any(is.na(lbs))) NA else as.numeric(all(lbs > margin))
  pipe <- if (is.na(po_p)) NA else if (po_p < .05) fb_rej else clmm_rej
  c(po = as.numeric(po_p < .05), clmm = clmm_rej, fb = fb_rej, pipe = pipe)
}

one <- function(i, bEA, bRF, sid) {
  set.seed(1e5 * sid + i)
  d <- simulate(bEA, bRF)
  a <- analyse(d, "EA", 0); r <- analyse(d, "RF", DELTA)
  c(EA = a, RF = r)
}

L <- log
scen <- list(
  S1_PO_holds          = list(EA = L(rep(1.5, 4)),         RF = L(rep(1, 4))),
  S2_EA_lifts_floor    = list(EA = L(c(2.5, 2, 1.5, 1.1)), RF = L(rep(1, 4))),
  S2b_EA_all_positive  = list(EA = L(c(2.5, 2, 1.7, 1.5)), RF = L(rep(1, 4))),
  S3_RF_refusal_cost   = list(EA = L(c(2.5, 2, 1.5, 1.1)), RF = L(c(0.8, 1, 1.1, 1.2))),
  S4_null_at_one_thr   = list(EA = L(c(1, 1.5, 2, 2)),     RF = L(c(2/3, 1, 1.2, 1.2)))
)
res <- list()
for (s in seq_along(scen)) {
  t0 <- Sys.time()
  r <- do.call(rbind, mclapply(seq_len(reps), one, bEA = scen[[s]]$EA, bRF = scen[[s]]$RF,
                               sid = s, mc.cores = cores))
  r <- as.data.frame(r)
  m <- function(x) mean(x, na.rm = TRUE)
  ok <- !is.na(r$EA.pipe) & !is.na(r$RF.pipe)
  res[[s]] <- data.frame(scenario = names(scen)[s], P = P, reps = nrow(r), valid = sum(ok),
    EA_PO_violated = m(r$EA.po), EA_clmm = m(r$EA.clmm), EA_fallback = m(r$EA.fb), EA_pipeline = m(r$EA.pipe),
    RF_PO_violated = m(r$RF.po), RF_clmm = m(r$RF.clmm), RF_fallback = m(r$RF.fb), RF_pipeline = m(r$RF.pipe),
    joint_pipeline = mean(r$EA.pipe[ok] == 1 & r$RF.pipe[ok] == 1),
    joint_fallback = m(r$EA.fb == 1 & r$RF.fb == 1))
  print(res[[s]]); cat("elapsed", format(Sys.time() - t0), "\n"); flush.console()
  write.csv(do.call(rbind, res), out, row.names = FALSE)
}
