from Crypto.Util.number import long_to_bytes

N = 65667982563395257456152578363358687414628050739860770903063206052667362178166666380390723634587933595241827767873104710537142458025201334420236653463444534018710274020834864080096247524541536313609304410859158429347482458882414275205742819080566766561312731091051276328620677195262137013588957713118640118673
e = 65537
c = 58443816925218320329602359198394095572237417576497896076618137604965419783093911328796166409276903249508047338019341719597113848471431947372873538253571717690982768328452282012361099369599755904288363602972252305949989677897650696581947849811037791349546750246816657184156675665729104603485387966759433211643
d = 14647215605104168233120807948419630020096019740227424951721591560155202409637919482865428659999792686501442518131270040719470657054982576354654918600616933355973824403026082055356501271036719280033851192012142309772828216012662939598631302504166489383155079998940570839539052860822636744356963005556392864865

# RSA decrypt: m_recovered = c^d mod N
# But flag is 131 bytes = 1048 bits > N (~1024 bits)
# So original m = m_recovered + k*N for some k >= 0

m_recovered = pow(c, d, N)
print(f"N bit length: {N.bit_length()}")
print(f"m_recovered bit length: {m_recovered.bit_length()}")

FLAG_LEN = 131  # bytes

# Try common CTF flag prefixes
prefixes = [b"CTF{", b"flag{", b"picoCTF{", b"FLAG{", b"ctf{", b"DUCTF{", b"HTB{", b"corCTF{"]

for prefix in prefixes:
    suffix_len = FLAG_LEN - len(prefix)
    if suffix_len < 0:
        continue

    m_min = int.from_bytes(prefix, 'big') * (256 ** suffix_len)
    m_max = (int.from_bytes(prefix, 'big') + 1) * (256 ** suffix_len)

    k_min = max(0, (m_min - m_recovered) // N)
    k_max = (m_max - m_recovered) // N + 1

    for k in range(k_min, k_max + 1):
        m = m_recovered + k * N
        if m_min <= m < m_max:
            flag_bytes = long_to_bytes(m)
            if len(flag_bytes) == FLAG_LEN:
                try:
                    flag_str = flag_bytes.decode('ascii')
                    if all(32 <= ord(ch) <= 126 for ch in flag_str):
                        print(f"[+] Found flag: {flag_str}")
                except Exception:
                    print(f"[+] Flag bytes: {flag_bytes}")
