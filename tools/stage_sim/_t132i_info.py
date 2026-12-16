import sys, json, time, sim33, t132i_s3 as S3, t132i_s6 as S6
l = json.load(open(sys.argv[1]))
for L, A, N in json.loads(sys.argv[2]):
    q, p = S3.tr(l, L, A, N); print(L, A, N, {k: (q[k][0] if hasattr(q[k], '__len__') else q[k]) for k in ('res', 'fr', 'used', 'cap_n', 'frost_f', 'sprite_f', 'peak_heat', 'frb_n', 'fuel')}, 'ymax', round(p[:, 1].max()), 'at A', p[min(A, len(p)-1)].round())
t = time.time(); print(S6.evals(l), round(time.time() - t, 1), 's')
