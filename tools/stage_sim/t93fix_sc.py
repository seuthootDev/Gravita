# INBOX 93: 배치 JSON 파일들의 우회 수(방치 + 한 번 밀기 + 떠나기만 WIN)
import sys, json, t93fix_loc as Q, t132c_lay as T
for f in sys.argv[1:]:
    s = json.load(open(f)); Q.setl(s)
    if 'th' not in s: T.TANKER = dict(Q.TK_D); T.SEAL = dict(Q.SL_D)
    print(f, Q.shortcut(s), flush=True)
