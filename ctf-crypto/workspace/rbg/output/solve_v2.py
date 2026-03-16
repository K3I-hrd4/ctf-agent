from math import gcd

N = 9288011389664837847963670837039196937548434573294469245501561784245642854634445047
p = 87569276771316598432602743640004330672211
q = 106064726489863337434900206767547070156877
phi = (p-1)*(q-1)

with open('/workspace/rbg/rbg/output.txt') as f:
    lines = f.readlines()
cs = [int(l.strip()) for l in lines[1:]]

# K values (observed)
K_val_0 = 4338409396259243124954126338321504157711175696720857019634167574373142362617572684
K_val_1 = 8269976479166655137136088980193760359457801416596958728177706825763896558964823731
K_val_2 = 7733673325827585072641081027528249224367884527365318542821611960778806839689245347

# From observed K values, determine the relative k values
# K_val_0 -> delta=0, K_val_1 -> delta=1, K_val_2 -> delta=2
K_to_delta = {K_val_0: 0, K_val_1: 1, K_val_2: 2}

# Compute deltas for each transition
deltas = []
for i in range(12):
    Ki = cs[i+1] * pow(pow(cs[i], 3, N), -1, N) % N
    deltas.append(K_to_delta[Ki])

print(f"Deltas: {deltas}")

# Compute the constant parts C_j for each j (1-indexed, C_j = A_j*1337 - (A_j*k_base + D_j)*N)
# C_1 = 0 (e_1 itself, no constant)
# C_{j+1} = 3*C_j + 1337 - (k_base + delta_{j-1})*N

# We parameterize: C_j = alpha_j * 1337 - (beta_j * k_base + gamma_j) * N
# alpha_j, beta_j, gamma_j follow a recurrence

alpha = [0] * 14  # alpha[1..13]
beta  = [0] * 14
gamma = [0] * 14

alpha[1] = 0; beta[1] = 0; gamma[1] = 0  # C_1 = 0

for j in range(1, 13):
    delta_j = deltas[j-1]  # transition from e_{j+1} to e_{j+2} uses K[j-1]
    alpha[j+1] = 3*alpha[j] + 1
    beta[j+1]  = 3*beta[j] + 1  # k_base coefficient
    gamma[j+1] = 3*gamma[j] + delta_j  # extra wrap correction

print("C_j = alpha*1337 - (beta*k_base + gamma)*N:")
for j in range(1, 14):
    print(f"  j={j}: C_j = {alpha[j]}*1337 - ({beta[j]}*k_base + {gamma[j]})*N")

# For each k_base in {0,1,2}, try to find m
for k_base in range(3):
    print(f"\n=== k_base = {k_base} ===")

    # C_j for this k_base
    def C(j):
        return alpha[j]*1337 - (beta[j]*k_base + gamma[j])*N

    # L_j = c_0 * ... wait, let me recompute
    # e_{j+1} = 3^j * e_1 + C_j (as integers, not mod N)
    # c_j = m^(e_{j+1}) mod N = m^(3^j * e_1) * m^(C_j) mod N = c_0^(3^j) * m^(C_j) mod N
    # So L_j = c_j * c_0^(-3^j) = m^(C_j) mod N

    m_candidates = []

    for j in range(2, 14):
        Cj = C(j)
        Lj = cs[j-1] * pow(pow(cs[0], pow(3, j-1, phi), N), -1, N) % N

        # m = Lj^(Cj^{-1} mod phi(N)) mod N IF gcd(Cj, phi) = 1
        g = gcd(abs(Cj), phi)
        if g == 1:
            Cj_inv = pow(Cj % phi, -1, phi)
            m_cand = pow(Lj, Cj_inv, N)
            m_cand_bytes = m_cand.to_bytes((m_cand.bit_length() + 7) // 8, 'big')
            try:
                s = m_cand_bytes.decode('ascii')
                if all(32 <= ord(c) < 127 for c in s):
                    print(f"  j={j}: PRINTABLE FLAG: {s}")
            except:
                pass
            m_candidates.append(m_cand)
        else:
            print(f"  j={j}: gcd(C_j, phi) = {g}, skipping")

    # Check consistency among candidates
    unique = set(m_candidates)
    print(f"  Unique m candidates: {len(unique)}")
    if len(unique) == 1:
        m = list(unique)[0]
        m_bytes = m.to_bytes((m.bit_length() + 7) // 8, 'big')
        print(f"  Consistent m (bits={m.bit_length()}): {m_bytes[:20]}...")
