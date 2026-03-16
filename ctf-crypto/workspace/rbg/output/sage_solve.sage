N = 9288011389664837847963670837039196937548434573294469245501561784245642854634445047
p = 87569276771316598432602743640004330672211
q = 106064726489863337434900206767547070156877
assert p * q == N

K0 = 4338409396259243124954126338321504157711175696720857019634167574373142362617572684

# Find all 1337th roots of K0 mod p and mod q
Fp = GF(p)
Fq = GF(q)

K0p = Fp(K0)
K0q = Fq(K0)

print("Finding 1337th roots mod p...")
roots_p = K0p.nth_root(1337, all=True)
print(f"Number of roots mod p: {len(roots_p)}")

print("Finding 1337th roots mod q...")
roots_q = K0q.nth_root(1337, all=True)
print(f"Number of roots mod q: {len(roots_q)}")

# CRT to combine
from itertools import product

print(f"Total candidates: {len(roots_p) * len(roots_q)}")

flag_found = False
for rp, rq in product(roots_p, roots_q):
    rp_int = int(rp)
    rq_int = int(rq)
    # CRT: find m such that m ≡ rp (mod p) and m ≡ rq (mod q)
    # m = rp + p * ((rq - rp) * p_inv mod q)
    p_inv_q = int(Fq(p)^(-1))
    m = rp_int + p * (((rq_int - rp_int) * p_inv_q) % q)
    m = m % N

    # Check if m is a valid ASCII flag
    try:
        flag_bytes = m.to_bytes((m.bit_length() + 7) // 8, 'big')
        flag_str = flag_bytes.decode('ascii')
        if 'flag' in flag_str.lower() or 'ctf' in flag_str.lower() or '{' in flag_str:
            print(f"FLAG FOUND: {flag_str}")
            flag_found = True
            break
    except:
        pass

if not flag_found:
    print("No obvious flag found, checking all candidates...")
    for rp, rq in product(roots_p, roots_q):
        rp_int = int(rp)
        rq_int = int(rq)
        p_inv_q = int(Fq(p)^(-1))
        m = rp_int + p * (((rq_int - rp_int) * p_inv_q) % q)
        m = m % N
        try:
            flag_bytes = m.to_bytes((m.bit_length() + 7) // 8, 'big')
            flag_str = flag_bytes.decode('ascii')
            if all(32 <= b < 127 for b in flag_bytes) and len(flag_bytes) > 5:
                print(f"Printable: {flag_str}")
        except:
            pass
