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


def euclidean_division_steps(first: int, second: int) -> list[tuple[int, int, int, int]]:
    """EKUB hisobida ishlatiladigan bo'lish va qoldiq qadamlarini qaytaradi."""
    steps = []
    while second:
        quotient, remainder = divmod(first, second)
        steps.append((first, quotient, second, remainder))
        first, second = second, remainder
    return steps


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


def text_to_block_groups(text: str, key: RSAKey) -> list[list[int]]:
    """Har bir UTF-8 baytini RSA modulidan kichik bit bo'laklariga ajratadi."""
    block_width = min(8, key.n.bit_length() - 1)
    blocks_per_byte = (8 + block_width - 1) // block_width
    groups = []

    for byte in text.encode("utf-8"):
        byte_bits = f"{byte:08b}".ljust(blocks_per_byte * block_width, "0")
        group = [
            int(byte_bits[start : start + block_width], 2)
            for start in range(0, len(byte_bits), block_width)
        ]
        groups.append(group)

    return groups


def encrypt_text(text: str, key: RSAKey) -> list[int]:
    """UTF-8 baytlarini modulga sig'adigan bit bo'laklari bilan shifrlaydi."""
    groups = text_to_block_groups(text, key)
    return [
        encrypt_number(block, key)
        for group in groups
        for block in group
    ]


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
    print("RSA ochiq kalit va yopiq kalit juftligidan foydalanadi.")
    print("Kalit yaratishdan oldin p va q tub, turli sonlar ekanligi tekshirildi.")
    print(f"\n1-qadam — tub sonlarni tanlash: p={key.p}, q={key.q}.")
    print("  Tub son faqat 1 ga va o'ziga qoldiqsiz bo'linadi.")
    print("  Ular turli bo'lishi kerak; aks holda RSA kaliti to'g'ri tuzilmaydi.")
    print(f"\n2-qadam — modulni hisoblash: n = p * q = {key.p} * {key.q} = {key.n}.")
    print("  n ochiq va yopiq kalitlarning ikkalasida ham ishlatiladi.")
    print(f"  Shifrlanadigan son 0 dan n-1 gacha bo'lishi shuning uchun kerak.")
    print(
        f"\n3-qadam — phi(n) ni hisoblash: phi(n) = (p-1) * (q-1) = "
        f"{key.p - 1} * {key.q - 1} = {key.phi}."
    )
    print("  phi(n) — n dan kichik, n bilan o'zaro tub sonlar soni.")
    print("  RSA'da u yopiq kalit darajasini hisoblashda kerak bo'ladi.")
    print(
        f"\n4-qadam — ochiq darajani tanlash: e={key.e}. "
        f"EKUB(e, phi(n)) = "
        f"{gcd(key.e, key.phi)}."
    )
    print("  e qiymati phi(n) bilan umumiy bo'luvchisi 1 bo'lishi uchun tanlanadi.")
    print("  EKUB algoritmining bo'lish-qoldiq qadamlarini ko'ramiz:")
    for dividend, quotient, divisor, remainder in euclidean_division_steps(
        key.phi, key.e
    ):
        print(f"    {dividend} = {quotient} * {divisor} + {remainder}.")
    print("  Oxirgi noldan farqli qoldiq 1: demak, EKUB(e, phi(n)) = 1.")
    quotient = (key.e * key.d - 1) // key.phi
    print(
        f"\n5-qadam — yopiq darajani topish: d={key.d}. "
        f"e*d = {key.e * key.d} = "
        f"{quotient}*{key.phi} + 1."
    )
    print(
        f"  Shuning uchun e*d mod phi(n) = {(key.e * key.d) % key.phi}."
    )
    print(
        "  Evklid qadamlarini orqaga qo'yib, e*d mod phi(n)=1 shartini "
        "qanoatlantiradigan d olinadi."
    )
    print(f"\nNatija — ochiq kalit (e, n) = ({key.e}, {key.n}).")
    print("  Uni shifrlash uchun ishlatamiz.")
    print(f"Natija — yopiq kalit (d, n) = ({key.d}, {key.n}).")
    print("  Uni deshifrlash uchun ishlatamiz. Haqiqiy tizimda d sir saqlanadi.")
    if key.e >= key.phi:
        print(
            "  Eslatma: bu eng kichik sonlar misolida e phi(n) dan katta "
            "chiqdi; kalit ishlaydi, ammo xavfsiz emas."
        )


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
    print("Bu yerda m — asl xabar soni, c — shifrlangan natija.")
    print(f"\n1-qadam — xabarni belgilash: m = {number}.")
    print(f"  Kiritilgan m soni n={key.n} dan kichik bo'lishi shart.")
    print(f"\n2-qadam — ochiq kalit bilan shifrlash:")
    print(
        f"  c = m^e mod n = {number}^{key.e} mod {key.n} = {encrypted}."
    )
    print("  'mod n' degani darajaga ko'tarilgandan keyingi qoldiqni olish.")
    print(f"\n3-qadam — yopiq kalit bilan deshifrlash:")
    print(
        f"  m = c^d mod n = {encrypted}^{key.d} mod {key.n} = {decrypted}."
    )
    print(
        f"\nTekshiruv — avvalgi xabar {number}, qayta ochilgan xabar "
        f"{decrypted}. Qiymatlar teng: {number == decrypted}."
    )


def run_text_demo(key: RSAKey) -> None:
    text = input("\nShifrlanadigan matnni kiriting (misol: Salom, O'zbekiston!): ")
    source_bytes = list(text.encode("utf-8"))
    block_width = min(8, key.n.bit_length() - 1)
    block_groups = text_to_block_groups(text, key)
    plain_blocks = [block for group in block_groups for block in group]
    ciphertext = [encrypt_number(block, key) for block in plain_blocks]
    opened_blocks = [decrypt_number(block, key) for block in ciphertext]
    decrypted = decrypt_text(ciphertext, key)

    print("\n2-QISM: MATNNI SHIFRLASH VA DESHIFRLASH")
    print(f"\n1-qadam — asl xabar: {text!r}.")
    print("  Matn RSA'ga to'g'ridan-to'g'ri berilmaydi; avval baytga o'tadi.")
    print(f"\n2-qadam — UTF-8 kodlash: matn baytlari = {source_bytes}.")
    print("  UTF-8 harflar va belgilarni sonlar (baytlar) orqali ifodalaydi.")
    print(
        f"\n3-qadam — baytlarni kichik bloklarga ajratish: "
        f"har blok {block_width} bit."
    )
    print(f"  Sabab: RSA bloki n={key.n} dan kichik bo'lishi kerak.")
    for index, (byte, group) in enumerate(zip(source_bytes, block_groups), start=1):
        print(
            f"  Bayt {index}: {byte} = {byte:08b} (ikkilik) "
            f"-> RSA bloklari {group}."
        )
    print("\n4-qadam — har bir blokni ochiq kalit bilan shifrlash:")
    print(f"  Har bir m blok uchun c = m^e mod n = m^{key.e} mod {key.n}.")
    for index, (plain_block, cipher_block) in enumerate(
        zip(plain_blocks, ciphertext), start=1
    ):
        print(f"  Blok {index}: {plain_block} -> {cipher_block}.")
    print(f"  To'liq shifr sonlari: {ciphertext}.")
    print("\n5-qadam — yopiq kalit bilan deshifrlash:")
    print(f"  Har bir c uchun m = c^d mod n = c^{key.d} mod {key.n}.")
    print(f"  Ochilgan RSA bloklari: {opened_blocks}.")
    print("\n6-qadam — bloklarni bayt va matnga qaytarish:")
    print(f"  Natija UTF-8 matni: {decrypted!r}.")
    print(f"  Asl matn bilan bir xil: {text == decrypted}.")


def main() -> None:
    print("=" * 64)
    print("RSA — INTERAKTIV, QADAM-BAQADAM TUSHUNTIRILGAN O'QUV DASTURI")
    print("=" * 64)
    print(
        "\nRSA — ochiq kalit bilan shifrlab, yopiq kalit bilan xabarni "
        "qayta ochish usuli."
    )
    print("Belgilar: p, q — tub sonlar; n — modul; e — ochiq daraja; d — yopiq daraja.")
    print("m — asl xabar soni, c — shifrlangan son.")
    print(
        f"\np va q uchun {MIN_DEMO_PRIME}-{MAX_DEMO_PRIME} oralig'idagi "
        "ikkita turli tub son kiriting."
    )
    print(
        "Tub son faqat 1 ga va o'ziga bo'linadi. Eng kichik ikki turli tub "
        "son — 2 va 3."
    )
    print(
        f"Misol uchun Enter bossangiz, p={DEFAULT_P}, q={DEFAULT_Q} "
        "ishlatiladi."
    )
    print("Har bir hisobdan so'ng dastur uning nimaga kerakligini ham izohlaydi.")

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
    print(f"  1 — son (misol: 123; 0 dan {key.n - 1} gacha)")
    print("  2 — matn (misol: Salom, O'zbekiston! yoki Salom 🌍)")
    print(
        "Son tanlasangiz, bitta son shifrlanadi. Matn tanlasangiz, "
        "UTF-8 baytlar va RSA bloklari alohida-alohida tushuntiriladi."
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
        "\nXAVFSIZLIK ESLATMASI: dastur kichik kalit va soddalashtirilgan "
        "matn kodlashidan foydalanadi. Bu faqat dars uchun; haqiqiy maxfiy "
        "ma'lumotlarni himoyalash uchun ishlatmang."
    )


if __name__ == "__main__":
    main()
