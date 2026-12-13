# Gateway trust-boundary latency

Paired measurement on this branch. Not part of the v1.4.0 sweep
(`--since 20260904T1240`). The unauthenticated `direct` arm leaves
`BRIDGE_SHARED_SECRET` unset. The `direct-trust` arm sets that secret
and sends `X-Gateway-Trust` on every request. Same four operations,
VU=1, 20000 iterations, 3 repeats. Raw runs are under
`bench/results/trust-boundary/`.

Delta is the trust-secret median minus the unauthenticated direct
median, in milliseconds. The range is the envelope of the repeat
values: lowest trust repeat minus highest direct repeat, through
highest trust repeat minus lowest direct repeat.

The noise floor is the published direct VU=1 repeat spread (max − min)
from `t7-latency-full:results/metrics/latency-full.csv`. A median delta
is below that floor when its absolute value is smaller than the spread
for the same operation and percentile.

| operation | percentile | direct median [min–max] | direct-trust median [min–max] | delta median | delta range | noise floor | vs floor |
| --- | --- | --- | --- | --- | --- | --- | --- |
| list_tables | p50 | 0.605417 [0.574729–0.618042] | 0.612355 [0.574063–0.651250] | 0.006938 | -0.043979 to 0.076521 | 0.012250 | below |
| list_tables | p95 | 1.141559 [1.053515–1.271758] | 1.184309 [1.105585–1.240838] | 0.042750 | -0.166173 to 0.187324 | 0.027410 | above |
| list_tables | p99 | 1.822769 [1.625280–2.666391] | 2.062250 [1.726081–2.160342] | 0.239481 | -0.940310 to 0.535062 | 0.059319 | above |
| list_tables | floor run ids | 20260904T124010Z-direct-vus1-iter20000-r1 20260904T124203Z-direct-vus1-iter20000-r2 20260904T124356Z-direct-vus1-iter20000-r3 | | | | | |
| describe_schema | p50 | 1.342729 [1.315625–1.372479] | 1.347792 [1.331709–1.392250] | 0.005062 | -0.040770 to 0.076625 | 0.002917 | above |
| describe_schema | p95 | 2.096977 [1.951421–2.346625] | 2.155379 [2.055216–2.235588] | 0.058402 | -0.291409 to 0.284167 | 0.020927 | above |
| describe_schema | p99 | 3.328483 [2.871540–4.984460] | 3.619275 [3.236969–3.765231] | 0.290792 | -1.747491 to 0.893691 | 0.051361 | above |
| describe_schema | floor run ids | 20260904T124010Z-direct-vus1-iter20000-r1 20260904T124203Z-direct-vus1-iter20000-r2 20260904T124356Z-direct-vus1-iter20000-r3 | | | | | |
| get_rows | p50 | 0.466708 [0.451063–0.471208] | 0.464667 [0.458875–0.475709] | -0.002041 | -0.012333 to 0.024646 | 0.022125 | below |
| get_rows | p95 | 0.762460 [0.713936–0.826961] | 0.780840 [0.751762–0.804000] | 0.018380 | -0.075199 to 0.090064 | 0.025711 | below |
| get_rows | p99 | 1.324931 [1.201563–1.885194] | 1.414996 [1.308441–1.532265] | 0.090065 | -0.576753 to 0.330702 | 0.018564 | above |
| get_rows | floor run ids | 20260904T124010Z-direct-vus1-iter20000-r1 20260904T124203Z-direct-vus1-iter20000-r2 20260904T124356Z-direct-vus1-iter20000-r3 | | | | | |
| run_query | p50 | 1.125583 [1.113709–1.138146] | 1.124959 [1.111625–1.141541] | -0.000624 | -0.026521 to 0.027832 | 0.003457 | below |
| run_query | p95 | 1.613787 [1.514095–1.776844] | 1.658875 [1.585169–1.660387] | 0.045088 | -0.191675 to 0.146292 | 0.014831 | above |
| run_query | p99 | 2.581388 [2.389760–3.482794] | 2.648274 [2.395691–2.904581] | 0.066886 | -1.087103 to 0.514821 | 0.045932 | above |
| run_query | floor run ids | 20260904T124010Z-direct-vus1-iter20000-r1 20260904T124203Z-direct-vus1-iter20000-r2 20260904T124356Z-direct-vus1-iter20000-r3 | | | | | |

The v1.4.0 sweep was not re-run. Files under `bench/results/runs/` whose run ids start at or after `20260904T1240` were not modified.

