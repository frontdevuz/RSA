"""A small, educational RSA example (not suitable for real-world security)."""

P = 61
Q = 53
N = P * Q
PHI = (P - 1) * (Q - 1)
E = 17
D = 2753


def encrypt_number(value: int) -> int:
    """Encrypt one integer in the range [0, N)."""
    if not 0 <= value < N:
        raise ValueError(f"Son 0 dan {N - 1} gacha bo'lishi kerak.")
    return pow(value, E, N)


def decrypt_number(value: int) -> int:
    """Decrypt one RSA ciphertext integer."""
    if not 0 <= value < N:
        raise ValueError(f"Shifr 0 dan {N - 1} gacha bo'lishi kerak.")
    return pow(value, D, N)


def encrypt_text(text: str) -> list[int]:
    """Encrypt UTF-8 bytes individually so Uzbek and other Unicode text works."""
    return [pow(byte, E, N) for byte in text.encode("utf-8")]


def decrypt_text(ciphertext: list[int]) -> str:
    """Decrypt byte-wise RSA ciphertext and decode it as UTF-8."""
    decrypted_bytes = bytearray()
    for value in ciphertext:
        if not 0 <= value < N:
            raise ValueError(f"Shifr bo'laklari 0 dan {N - 1} gacha bo'lishi kerak.")
        byte = pow(value, D, N)
        if byte > 255:
            raise ValueError("Shifrdan noto'g'ri bayt qiymati olindi.")
        decrypted_bytes.append(byte)
    return decrypted_bytes.decode("utf-8")


def main() -> None:
    print("RSA shifrlash va deshifrlash (o'quv uchun)")
    print(f"Ochiq kalit: (e={E}, n={N})")
    print(f"Yopiq kalit: (d={D}, n={N})")
    print("\n1) Son")
    print("2) Matn")

    choice = input("Tanlang (1 yoki 2): ").strip()
    if choice == "1":
        try:
            number = int(input(f"Sonni kiriting (0-{N - 1}): ").strip())
            encrypted = encrypt_number(number)
            decrypted = decrypt_number(encrypted)
        except ValueError as error:
            print(f"Xatolik: {error}")
            return

        print(f"Shifrlangan son: {encrypted}")
        print(f"Deshifrlangan son: {decrypted}")
    elif choice == "2":
        text = input("Matnni kiriting: ")
        encrypted = encrypt_text(text)
        decrypted = decrypt_text(encrypted)
        print(f"Shifrlangan qiymatlar: {encrypted}")
        print(f"Deshifrlangan matn: {decrypted}")
    else:
        print("Xatolik: faqat 1 yoki 2 ni tanlang.")


if __name__ == "__main__":
    main()
