N = 9288011389664837847963670837039196937548434573294469245501561784245642854634445047
p = 87569276771316598432602743640004330672211
q = 106064726489863337434900206767547070156877
assert p * q == N

K0 = 4338409396259243124954126338321504157711175696720857019634167574373142362617572684

Fp = GF(p)
Fq = GF(q)

K0p = Fp(K0)
K0q = Fq(K0)

roots_p = K0p.nth_root(1337, all=True)
roots_q = K0q.nth_root(1337, all=True)
print(f"Roots mod p: {len(roots_p)}, mod q: {len(roots_q)}")

from itertools import product
p_inv_q = int(Fq(p)^(-1))

for rp, rq in product(roots_p, roots_q):
    rp_int = int(rp)
    rq_int = int(rq)
    m = (rp_int + p * (((rq_int - rp_int) * p_inv_q) % q)) % N
    m_int = int(m)
    m_bytes = m_int.to_bytes((m_int.bit_length() + 7) // 8, 'big')
    print(f"m = {m_int}")
    print(f"  bytes ({len(m_bytes)}): {m_bytes}")
    try:
        print(f"  str: {m_bytes.decode('latin-1')}")
    except:
        pass
