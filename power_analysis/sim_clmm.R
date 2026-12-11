# Simulation-based power analysis that fits the planned CLMMs directly
# (response to R3.C4). Joint power is estimated as the proportion of
# replications in which BOTH confirmatory tests reject on the SAME simulated
# data set, so no independence assumption between the two tests is needed.
#
# Design (Section VII): P prompt pairs x 3 LLMs x 2 conditions x 3 runs.
# EA and RF are scored on the same responses; their latent scores are
# correlated (rho_e) and so are the prompt-specific refactoring effects (rho_b).
#
# Planned model (fitted to each outcome separately):
#   clmm(Y ~ cond + llm + smell + (1 + cond | prompt) + (1 | prompt:llm))
# H0,1 rejected if lower 95% Wald bound of theta_EA > 1;
# H0,2 rejected if lower 95% Wald bound of theta_RF > 2/3.
#
# Usage: Rscript sim_clmm.R <reps> <cores> <out.csv>
suppressPackageStartupMessages({library(ordinal); library(MASS); library(parallel)})
args <- commandArgs(TRUE)
reps  <- as.integer(args[1]); cores <- as.integer(args[2]); out <- args[3]

ALPHA <- c(-1.5, -0.5, 0.5, 1.5)          # thresholds, 5-point scale
SD_U <- 1.0; SD_V <- 0.7                  # prompt, prompt x LLM
GAMMA <- c(0, 0.3, -0.3)                  # LLM effects
SMELL_SD <- 0.3                           # smell-type effects
RHO_E <- -0.3; RHO_B <- -0.3              # EA-RF correlations (trade-off)

simulate <- function(P, bEA, bRF, tau) {
  smell <- rep(1:8, length.out = P)       # capped stratified sampling
  sEA <- rnorm(8, 0, SMELL_SD); sRF <- rnorm(8, 0, SMELL_SD)
  uEA <- rnorm(P, 0, SD_U); uRF <- rnorm(P, 0, SD_U)
  B <- mvrnorm(P, c(0, 0), tau^2 * matrix(c(1, RHO_B, RHO_B, 1), 2))
  vEA <- matrix(rnorm(P * 3, 0, SD_V), P); vRF <- matrix(rnorm(P * 3, 0, SD_V), P)
  d <- expand.grid(run = 1:3, cond = 0:1, llm = 1:3, prompt = 1:P)
  p <- d$prompt; l <- d$llm; c <- d$cond
  # correlated logistic errors via a Gaussian copula
  z <- mvrnorm(nrow(d), c(0, 0), matrix(c(1, RHO_E, RHO_E, 1), 2))
  eEA <- qlogis(pnorm(z[, 1])); eRF <- qlogis(pnorm(z[, 2]))
  etaEA <- (bEA + B[p, 1]) * c + GAMMA[l] + sEA[smell[p]] + uEA[p] + vEA[cbind(p, l)]
  etaRF <- (bRF + B[p, 2]) * c + GAMMA[l] + sRF[smell[p]] + uRF[p] + vRF[cbind(p, l)]
  d$EA <- factor(findInterval(etaEA + eEA, ALPHA) + 1, levels = 1:5, ordered = TRUE)
  d$RF <- factor(findInterval(etaRF + eRF, ALPHA) + 1, levels = 1:5, ordered = TRUE)
  d$prompt <- factor(p); d$llm <- factor(l); d$smell <- factor(smell[p])
  d$pl <- factor(paste(p, l)); d$cond <- c
  d
}

lower_bound <- function(d, y) {
  f <- try(clmm(as.formula(paste(y, "~ cond + llm + smell + (1 + cond | prompt) + (1 | pl)")),
                data = d, link = "logit", Hess = TRUE, nAGQ = 1), silent = TRUE)
  if (inherits(f, "try-error")) return(c(NA, NA, 0))
  co <- summary(f)$coefficients
  est <- co["cond", "Estimate"]; se <- co["cond", "Std. Error"]
  conv <- as.integer(f$optRes$convergence == 0 && is.finite(se))
  c(est, est - qnorm(0.975) * se, conv)
}

one <- function(i, P, orEA, orRF, tau) {
  set.seed(100000 * P + 1000 * round(100 * orEA) + 10 * round(100 * orRF) + i)
  d <- simulate(P, log(orEA), log(orRF), tau)
  a <- lower_bound(d, "EA"); b <- lower_bound(d, "RF")
  c(estEA = a[1], lbEA = a[2], convEA = a[3], estRF = b[1], lbRF = b[2], convRF = b[3])
}

scen <- data.frame(P    = c(40,  60,  80,  40, 60, 60,  60),
                   orEA = c(1.5, 1.5, 1.5, 2,  2,  2,   1),
                   orRF = c(1,   1,   1,   1,  1,  0.9, 2/3),
                   tau  = 0.5)
# last row: both nulls at their boundary -> empirical type-I error of each test

res <- list()
for (k in seq_len(nrow(scen))) {
  s <- scen[k, ]; t0 <- Sys.time()
  r <- do.call(rbind, mclapply(seq_len(reps), one, P = s$P, orEA = s$orEA,
                               orRF = s$orRF, tau = s$tau, mc.cores = cores))
  r <- as.data.frame(r)
  ok <- r$convEA == 1 & r$convRF == 1 & !is.na(r$lbEA) & !is.na(r$lbRF)
  rejEA <- r$lbEA[ok] > 0; rejRF <- r$lbRF[ok] > log(2/3)
  res[[k]] <- data.frame(s, reps = sum(ok), powEA = mean(rejEA), powRF = mean(rejRF),
                         joint = mean(rejEA & rejRF), product = mean(rejEA) * mean(rejRF),
                         meanEstEA = mean(r$estEA[ok]), meanEstRF = mean(r$estRF[ok]))
  print(res[[k]]); cat("elapsed", format(Sys.time() - t0), "\n"); flush.console()
  write.csv(do.call(rbind, res), out, row.names = FALSE)
}
