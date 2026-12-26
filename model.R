library(quadprog)
library(jsonlite)
d <- do.call(rbind,lapply(2015:2025,function(y) read.csv(paste0("data/",y,".csv"))))
dates <- as.Date(d$Date)
stopifnot(all(diff(dates)>0),all(complete.cases(d)),all(d[-1]>0))
px <- 1/as.matrix(d[-1])
x <- px[-1,]/px[-nrow(px),]-1
dt <- dates[-1]
assets <- colnames(x)
p <- ncol(x)
eq <- rep(1/p,p)
reduce <- function(x) as.numeric(x)
mv <- function(z,goal=NULL) {
  A <- cbind(rep(1,p),diag(p))
  b <- c(1,rep(0,p))
  if(!is.null(goal)){ A <- cbind(A,colMeans(z)*252); b <- c(b,goal) }
  w <- solve.QP(cov(z)*252,rep(0,p),A,b,meq=1)$solution
  w <- pmax(w,0)
  w/sum(w)
}
# Rebalance at month start with only the preceding 504 observations.
ix <- which(dt>=as.Date("2017-01-01"))
ix <- ix[ix>504]
roll <- function(opt) {
  w <- eq
  ret <- turn <- numeric(length(ix))
  weights <- matrix(0,length(ix),p)
  month <- format(dt[ix],"%Y-%m")
  for(j in seq_along(ix)) {
    i <- ix[j]
    if(j==1 || month[j]!=month[j-1]){
      target <- if(opt)mv(x[(i-504):(i-1),]) else eq
      turn[j] <- sum(abs(w-target))/2
      w <- target
    }
    weights[j,] <- w
    ret[j] <- sum(w*x[i,])
    w <- w*(1+x[i,])/(1+ret[j])
  }
  stopifnot(max(abs(rowSums(weights)-1))<1e-8,min(weights)>=0)
  list(ret=ret,weights=weights,turn=turn)
}
a <- roll(TRUE);b <- roll(FALSE)
days <- dt[ix]
test <- which(days>=as.Date("2020-01-01"))
yr <- format(days,"%Y")
# GARCH(1,1) Gaussian quasi-likelihood, volatility in percentage points.
variance <- function(u,par) {
  w <- par[1];alpha <- par[2];beta <- par[3]
  c(w/(1-alpha-beta),as.numeric(stats::filter(w+alpha*u^2,beta,method="recursive",init=w/(1-alpha-beta))))
}
fit <- function(u) {
  unpack <- function(v) c(exp(v[1]),.999*exp(v[2:3])/(1+sum(exp(v[2:3]))))
  fn <- function(v) {
    h <- variance(u,unpack(v))[seq_along(u)]
    sum(log(h)+u^2/h)
  }
  res <- optim(c(log(var(u)*.05),log(2),log(17)),fn,method="L-BFGS-B",lower=c(-18,-10,-10),upper=c(1,10,10))
  stopifnot(res$convergence==0)
  unpack(res$par)
}
risk <- function(ret) {
  wealth <- cumprod(1+ret)
  q <- quantile(-ret,c(.95,.99),names=FALSE)
  c(prod(1+ret)^(252/length(ret))-1,sd(ret)*sqrt(252),min(wealth/cummax(c(1,wealth))[-1]-1),q[1],mean(-ret[-ret>=q[1]]),q[2],mean(-ret[-ret>=q[2]]),tail(wealth,1)-1)
}
report <- function(obj) {
  u <- obj$ret*100
  h <- numeric(length(days));pars <- list()
  for(y in as.character(2020:2025)){
    k <- which(yr==y)
    train <- (min(k)-504):(min(k)-1)
    par <- fit(u[train])
    pars[[y]] <- par
    h[k] <- variance(u[c(train,k)],par)[length(train)+seq_along(k)]
  }
  limit <- sqrt(h[test])*qnorm(.99)/100
  v <- obj$ret[test]
  list(stats=risk(v),hits=sum(-v>limit),bounds=quantile(limit,c(.5,.95),names=FALSE),
       params=pars,turn=sum(obj$turn[test])/6,weights=colMeans(obj$weights[test,]),
       year=sapply(2020:2025,function(y)prod(1+obj$ret[yr==y])-1),
       path=cumprod(1+v)*100,vol=sqrt(h[test]*252))
}
A <- report(a); B <- report(b)
z <- tail(x,504)
w0 <- mv(z)
front <- t(sapply(seq(sum(w0*colMeans(z))*252,max(colMeans(z))*252-1e-8,length.out=41),function(goal){
  w <- mv(z,goal)
  c(sqrt(252*var(reduce(z%*%w))),252*sum(colMeans(z)*w),w)
}))
stopifnot(all(diff(front[,1])>=-1e-7))
j <- ix[test]
end <- which(!duplicated(format(days[test],'%Y-%m'),fromLast=TRUE))
out <- list(n=nrow(d),start=d$Date[1],finish=tail(d$Date,1),test=length(test),assets=assets,
 corr=unname(cor(x[j,])),individual=unname(t(apply(x[j,],2,risk))),front=unname(front),equal=c(sd(reduce(z%*%eq))*sqrt(252),mean(z%*%eq)*252),days=as.character(days[test][end]),maxgap=max(as.numeric(diff(dates))))
for(key in c("A","B")){
  obj <- get(key)
  obj$path <- obj$path[end];obj$vol <- obj$vol[end]
  out[[key]] <- obj
}
write_json(out,"results.json",auto_unbox=TRUE,digits=10,pretty=TRUE)
colnames(front) <- c("vol","ret",assets)
write.csv(data.frame(vol=front[,1],ret=front[,2],front[,3:8],check.names=FALSE),"frontier.csv",row.names=FALSE)
print(A$stats);print(B$stats)
