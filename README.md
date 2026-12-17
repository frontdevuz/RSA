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

- RSA atamalari: tub sonlar `p`, `q`; modul `n`; ochiq daraja `e`;
  yopiq daraja `d`; asl xabar `m`; shifr `c`.
- Nega `p` va `q` tub, turli bo'lishi kerakligi.
- `n = p * q` hamda `phi(n) = (p-1) * (q-1)` hisoblari va ularning vazifasi.
- `e` tanlash sharti: `EKUB(e, phi(n)) = 1`.
- `d` ni Evklid algoritmi bilan topish va `e*d mod phi(n) = 1` tekshiruvi.
- Son uchun shifrlash `c = m^e mod n` va deshifrlash `m = c^d mod n`.
- Matn uchun UTF-8 baytlar, modulga sig'adigan bit bloklari, har bir blokning
  shifrlanishi va asl matnni qayta tiklash.
- Natijada asl xabar va deshifrlangan xabar mos kelishini tekshirish.

Juda kichik sonlar va soddalashtirilgan matn kodlashidan foydalaniladi.
Bu faqat o'quv namunasidir; haqiqiy maxfiy ma'lumotlarni himoyalash uchun
ishlatmang.
