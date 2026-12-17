# RSA — o'quv dasturi

Python'da yozilgan interaktiv RSA namuna dasturi. Kalitlarni yaratishni,
son yoki matnni shifrlashni va deshifrlashni qadamma-qadam tushuntiradi.

## Ishga tushirish

```bash
python rsa_demo.py
```

`p` va `q` uchun 2 dan 997 gacha bo'lgan turli tub sonlarni kiriting.
Qiymat so'ralganda Enter bossangiz, dastur misol sifatida `p=61` va `q=53`
dan foydalanadi. Keyin `1` ni tanlab son yoki `2` ni tanlab matn kiriting.
Eng kichik juftlik `p=2`, `q=3` ham o'quv namunasida ishlaydi.

## Dastur nimalarni ko'rsatadi?

- `n = p * q` va `phi(n) = (p-1) * (q-1)` hisoblarini;
- ochiq kalitdagi `e` hamda yopiq kalitdagi `d` qanday topilishini;
- `c = m^e mod n` shifrlash va `m = c^d mod n` deshifrlash formulalarini;
- matnning UTF-8 baytlarga, keyin modulga sig'adigan kichik bit bo'laklariga
  aylanishi va qayta matnga tiklanishini.

Juda kichik sonlar bilan RSA shifri ma'lumotni amalda himoya qilmaydi.
Bu faqat o'quv namunasidir; haqiqiy maxfiy ma'lumotlarni himoyalash uchun
ishlatmang.
