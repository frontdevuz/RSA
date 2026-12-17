"""RSA-ni darsda tushuntirish uchun mo'ljallangan interaktiv namuna."""

from dataclasses import dataclass
from math import gcd, isqrt

DEFAULT_P = 61
DEFAULT_Q = 53
MIN_DEMO_PRIME = 2
MAX_DEMO_PRIME = 997


@dataclass(frozen=True)
class RSAKey:
    p: int
    q: int
    n: int
    phi: int
    e: int
    d: int


def is_prime(number: int) -> bool:
    """Berilgan butun son tub bo'lsa True qaytaradi."""
    if number < 2:
        return False
    for divisor in range(2, isqrt(number) + 1):
        if number % divisor == 0:
            return False
    return True


def modular_inverse(number: int, modulus: int) -> int:
    """Evklid algoritmi yordamida number ning modul bo'yicha teskarisini topadi."""
    old_remainder, remainder = number, modulus
    old_coefficient, coefficient = 1, 0

    while remainder:
        quotient = old_remainder // remainder
        old_remainder, remainder = remainder, old_remainder - quotient * remainder
        old_coefficient, coefficient = (
            coefficient,
            old_coefficient - quotient * coefficient,
        )

    if old_remainder != 1:
        raise ValueError("e va phi(n) o'zaro tub bo'lishi kerak.")
    return old_coefficient % modulus


def create_key(p: int, q: int) -> RSAKey:
    """Tanlangan ikkita tub sondan o'quv RSA kalit juftligini yaratadi."""
    for name, value in (("p", p), ("q", q)):
        if not MIN_DEMO_PRIME <= value <= MAX_DEMO_PRIME:
            raise ValueError(
                f"{name} {MIN_DEMO_PRIME} dan {MAX_DEMO_PRIME} gacha bo'lishi kerak."
            )
        if not is_prime(value):
            raise ValueError(f"{name}={value} tub son emas.")

    if p == q:
        raise ValueError("p va q bir-biridan farqli bo'lishi kerak.")

    n = p * q
    phi = (p - 1) * (q - 1)
    e = 3
    while gcd(e, phi) != 1:
        e += 2
    d = modular_inverse(e, phi)
    return RSAKey(p=p, q=q, n=n, phi=phi, e=e, d=d)


def encrypt_number(value: int, key: RSAKey) -> int:
    """Bitta sonni ochiq kalit bilan shifrlaydi."""
    if not 0 <= value < key.n:
        raise ValueError(f"Son 0 dan {key.n - 1} gacha bo'lishi kerak.")
    return pow(value, key.e, key.n)


def decrypt_number(value: int, key: RSAKey) -> int:
    """Bitta shifrlangan sonni yopiq kalit bilan ochadi."""
    if not 0 <= value < key.n:
        raise ValueError(f"Shifr 0 dan {key.n - 1} gacha bo'lishi kerak.")
    return pow(value, key.d, key.n)


def encrypt_text(text: str, key: RSAKey) -> list[int]:
    """UTF-8 baytlarini modulga sig'adigan kichik bit bo'laklari bilan shifrlaydi."""
    block_width = min(8, key.n.bit_length() - 1)
    blocks_per_byte = (8 + block_width - 1) // block_width
    ciphertext = []

    for byte in text.encode("utf-8"):
        byte_bits = f"{byte:08b}".ljust(blocks_per_byte * block_width, "0")
        for start in range(0, len(byte_bits), block_width):
            block = int(byte_bits[start : start + block_width], 2)
            ciphertext.append(encrypt_number(block, key))

    return ciphertext


def decrypt_text(ciphertext: list[int], key: RSAKey) -> str:
    """Bit bo'laklarini ochib, asl UTF-8 matnni qayta tiklaydi."""
    block_width = min(8, key.n.bit_length() - 1)
    blocks_per_byte = (8 + block_width - 1) // block_width
    if len(ciphertext) % blocks_per_byte:
        raise ValueError("Matn shifrining bloklari to'liq emas.")

    decrypted_bytes = bytearray()
    for start in range(0, len(ciphertext), blocks_per_byte):
        byte_bits = "".join(
            f"{decrypt_number(block, key):0{block_width}b}"
            for block in ciphertext[start : start + blocks_per_byte]
        )
        decrypted_bytes.append(int(byte_bits[:8], 2))

    return decrypted_bytes.decode("utf-8")


def show_key_steps(key: RSAKey) -> None:
    """Kalit hosil bo'lishidagi hisoblarni o'quvchiga ko'rsatadi."""
    print("\n" + "-" * 64)
    print("1-QISM: RSA KALITLARINI YARATISH")
    print("-" * 64)
    print(f"1-qadam: p={key.p} va q={key.q} tub sonlar qilib tanlandi.")
    print(f"2-qadam: n = p * q = {key.p} * {key.q} = {key.n}.")
    print(
        f"3-qadam: phi(n) = (p-1) * (q-1) = "
        f"{key.p - 1} * {key.q - 1} = {key.phi}."
    )
    print(
        f"4-qadam: e={key.e} tanlandi, chunki EKUB(e, phi(n)) = "
        f"{gcd(key.e, key.phi)}."
    )
    quotient = (key.e * key.d - 1) // key.phi
    print(
        f"5-qadam: d={key.d} topildi. e*d = {key.e * key.d} = "
        f"{quotient}*{key.phi} + 1."
    )
    print(f"         Demak, e*d mod phi(n) = {(key.e * key.d) % key.phi}.")
    print(f"\nOchiq kalit (e, n) = ({key.e}, {key.n})")
    print(f"Yopiq kalit (d, n) = ({key.d}, {key.n})")
    print("Ochiq kalit shifrlash, yopiq kalit esa deshifrlash uchun ishlatiladi.")


def read_prime(name: str, default: int) -> int:
    answer = input(
        f"{name} tub sonini kiriting ({MIN_DEMO_PRIME}-{MAX_DEMO_PRIME}; "
        f"Enter = {default}): "
    ).strip()
    return default if not answer else int(answer)


def run_number_demo(key: RSAKey) -> None:
    number = int(input(f"\nShifrlanadigan butun son (0-{key.n - 1}; misol: 123): "))
    encrypted = encrypt_number(number, key)
    decrypted = decrypt_number(encrypted, key)

    print("\n2-QISM: SONNI SHIFRLASH VA DESHIFRLASH")
    print(f"1-qadam: asl son m = {number}.")
    print(
        f"2-qadam: c = m^e mod n = {number}^{key.e} mod {key.n} "
        f"= {encrypted} (shifrlangan son)."
    )
    print(
        f"3-qadam: m = c^d mod n = {encrypted}^{key.d} mod {key.n} "
        f"= {decrypted} (qayta ochilgan son)."
    )
    print(f"\nTekshiruv: asl son {number}, deshifrlangan son {decrypted}.")


def run_text_demo(key: RSAKey) -> None:
    text = input("\nShifrlanadigan matnni kiriting (misol: Salom, O'zbekiston!): ")
    source_bytes = list(text.encode("utf-8"))
    block_width = min(8, key.n.bit_length() - 1)
    ciphertext = encrypt_text(text, key)
    decrypted = decrypt_text(ciphertext, key)

    print("\n2-QISM: MATNNI SHIFRLASH VA DESHIFRLASH")
    print(f"1-qadam: asl matn = {text!r}.")
    print(f"2-qadam: matn UTF-8 baytlariga aylandi = {source_bytes}.")
    print(
        f"3-qadam: har bir bayt {block_width} bitli bo'laklarga bo'linadi "
        "(bo'laklar n dan kichik bo'lishi uchun)."
    )
    print("4-qadam: bo'laklar c = m^e mod n formulasi bilan shifrlanadi.")
    print(f"         Shifrlangan sonlar = {ciphertext}.")
    print("5-qadam: yopiq kalit bilan sonlar ochilib, baytlar matnga birlashtiriladi.")
    print(f"\nTekshiruv: deshifrlangan matn = {decrypted!r}.")


def main() -> None:
    print("=" * 64)
    print("RSA — INTERAKTIV, QADAM-BAQADAM TUSHUNTIRILGAN O'QUV DASTURI")
    print("=" * 64)
    print(
        "\nDastur RSA kalitlarini yaratish, son yoki matn shifrlash va "
        "deshifrlashni bosqichma-bosqich ko'rsatadi."
    )
    print(
        f"\np va q uchun {MIN_DEMO_PRIME}-{MAX_DEMO_PRIME} oralig'idagi "
        "ikkita turli tub son kiriting. Eng kichigi 2 va 3."
    )
    print(
        f"Enter bossangiz, tayyor misol ishlatiladi: p={DEFAULT_P}, q={DEFAULT_Q}."
    )

    try:
        p = read_prime("p", DEFAULT_P)
        q = read_prime("q", DEFAULT_Q)
        key = create_key(p, q)
    except ValueError as error:
        print(f"\nKiritilgan qiymat xato: {error}")
        return

    show_key_steps(key)

    print("\n" + "-" * 64)
    print("2. NIMANI SHIFRLAYMIZ?")
    print("  1 — son (misol: 123)")
    print("  2 — matn (misol: Salom, O'zbekiston!)")
    print(
        "Son bevosita shifrlanadi; matn UTF-8 baytlariga, so'ng modulga "
        "sig'adigan bit bo'laklariga aylantiriladi."
    )
    choice = input("Tanlang (1=son, 2=matn): ").strip()

    try:
        if choice == "1":
            run_number_demo(key)
        elif choice == "2":
            run_text_demo(key)
        else:
            print("\nXato tanlov: 1 (son) yoki 2 (matn) kiriting.")
            return
    except ValueError as error:
        print(f"\nKiritilgan qiymat xato: {error}")
        return

    print(
        "\nMuhim: kichik tub sonlar faqat o'quv uchun. RSA bu holda "
        "xavfsiz emas; haqiqiy maxfiy ma'lumotlar uchun ishlatmang."
    )


if __name__ == "__main__":
    main()
