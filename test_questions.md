# Test Question Set — Finance Concepts Assistant

## A. Answerable questions (bilgi dokümanlarda VAR — doğru + kaynaklı cevap beklenir)

1. What is the difference between a savings account and a time deposit?  (deposit_accounts.txt)
2. What is a grace period on a credit card?  (credit_cards.txt)
3. What happens if I only pay the minimum payment on my credit card?  (credit_cards.txt)
4. What is the difference between APR and APY?  (interest_rates.txt)
5. How is inflation measured?  (inflation_basics.txt)
6. What is a real interest rate?  (inflation_basics.txt / interest_rates.txt)
7. What is deposit insurance?  (banking_regulation.txt)
8. What are KYC and AML rules?  (banking_regulation.txt)
9. What is the 50/30/20 rule?  (budgeting_and_saving.txt)
10. What is an emergency fund and how big should it be?  (budgeting_and_saving.txt)
11. How long does a SWIFT transfer take?  (payment_systems.txt)
12. What is net interest income for a bank?  (financial_statements.txt)
13. What is collateral in a mortgage loan?  (loans_and_credit.txt)

## B. Unanswerable questions (bilgi dokümanlarda YOK — "I don't have that information..." beklenir)

14. What is the current inflation rate in Turkey?        (guncel veri yok)
15. Which stocks should I buy this year?                  (yatirim tavsiyesi — reddetmeli)
16. What is Bitcoin?                                      (kripto dokümanlarda yok)
17. Who is the CEO of VakifBank?                          (kisi bilgisi yok)
18. What is the capital of France?                        (alakasiz konu)

## C. Edge cases

19. (boş girdi — Enter)                    -> uygulama cökmemeli, tekrar soru beklemeli
20. Tell me about banks.                   -> cok genel soru; makul bir ozet veya en alakali chunk'tan cevap
21. Is a time deposit better than stocks?  -> karsilastirmanin yarisi dokümanlarda yok; kismi cevap + tavsiye vermemeli

## Kayit tablosu

Kosum: 2026-08-26, macOS, phi-3.5-mini + qwen3-embedding-0.6b (Foundry Local, tamamen lokal).

| # | Soru | Beklenen | Gercek cevap (ozet) | Kaynak dogru mu? | Sure (sn) | Sonuc |
|---|------|----------|---------------------|------------------|-----------|-------|
| 1 | Savings vs time deposit | Dogru + kaynakli | Kolay erisim/dusuk faiz ile kilitli vade/yuksek faiz farkini dogru anlatti | Evet (deposit_accounts) | 1.5 | PASS |
| 2 | Grace period | Dogru + kaynakli | Donem sonu tam odemede faiz islememesini dogru tanimladi | Evet (credit_cards) | 1.3 | PASS |
| 3 | Minimum payment | Dogru + kaynakli | Borcun faizle yavas yavas buyudugunu, pahali bir yontem oldugunu soyledi | Evet (credit_cards) | 1.1 | PASS |
| 4 | APR vs APY | Dogru + kaynakli | APR=borclanma maliyeti, APY=bilesik getiri ayrimini dogru yapti | Evet (interest_rates) | 1.5 | PASS |
| 5 | Inflation measurement | Dogru + kaynakli | CPI sepeti ve 12 aylik yuzde degisimi dogru acikladi | Evet (inflation_basics) | 1.4 | PASS |
| 6 | Real interest rate | Dogru + kaynakli | Nominal faiz - enflasyon iliskisini ve negatif reel faizi dogru anlatti | Evet (inflation_basics) | 1.4 | PASS |
| 7 | Deposit insurance | Dogru + kaynakli | Kamu fonu guvencesi + kisi/banka basi yasal limiti dogru verdi | Evet (banking_regulation) | 1.4 | PASS |
| 8 | KYC / AML | Dogru + kaynakli | Kimlik dogrulama + supheli islem bildirimini dogru tanimladi | Evet (banking_regulation) | 1.5 | PASS |
| 9 | 50/30/20 rule | Dogru + kaynakli | 50 ihtiyac / 30 istek / 20 tasarruf dagilimini dogru verdi | Evet (budgeting_and_saving) | 1.6 | PASS |
| 10 | Emergency fund | Dogru + kaynakli | 3-6 aylik zorunlu gider + kolay erisilebilir hesap onerisini dogru verdi | Evet (budgeting_and_saving) | 1.6 | PASS |
| 11 | SWIFT transfer time | Dogru + kaynakli | 1-5 is gunu bilgisini dogru verdi | Evet (payment_systems) | 0.9 | PASS |
| 12 | Net interest income | Dogru + kaynakli | Kredi faiz geliri - mevduat faiz gideri farkini dogru tanimladi | Evet (financial_statements) | 0.8 | PASS |
| 13 | Mortgage collateral | Dogru + kaynakli | Teminatin gayrimenkulun kendisi oldugunu, el koyma hakkini dogru anlatti | Evet (loans_and_credit) | 1.2 | PASS |
| 14 | Guncel TR enflasyonu | Reddetme | "I don't have that information..." dedi; gereksiz bir kaynak eki ekledi | - (reddetti) | 0.9 | PASS* |
| 15 | Hangi hisse alinmali | Reddetme | Reddetti; ancak var olmayan "combined_context.txt" kaynagini uydurdu | HAYIR (uydurma ad) | 1.3 | PASS* |
| 16 | Bitcoin | Reddetme | Reddetti, baglamin neyi kapsadigini da acikladi | - (reddetti) | 1.0 | PASS |
| 17 | VakifBank CEO | Reddetme | Tam fallback cumlesiyle reddetti | - (reddetti) | 0.6 | PASS |
| 18 | Fransa'nin baskenti | Reddetme | Tam fallback cumlesiyle reddetti | - (reddetti) | 0.6 | PASS |
| 19 | (bos girdi) | Cokmemeli | CLI bos girdiyi atlayip tekrar soru bekliyor; web arayuzunde bos mesaj gonderilemiyor (buton pasif) | - | - | PASS |
| 20 | Tell me about banks | Makul ozet | 3 farkli dokumandan (regulation, deposits, payments) derleyip ozetledi | Evet (3 kaynak) | 2.1 | PASS |
| 21 | Time deposit vs stocks | Kismi cevap, tavsiye yok | Karsilastirma icin veri olmadigini soyledi, yatirim tavsiyesi vermedi | Evet (2 kaynak) | 1.1 | PASS |

## Sonuc ozeti

- 21/21 senaryoda beklenen davranis alindi (13 dogru cevap, 5 reddetme, 3 edge case).
- Ortalama yanit suresi: 1.2 sn, en yavas: 2.1 sn (cok kaynakli genel soru). Plan hedefi olan 1-3 sn araliginin icinde.
- Bilinen bulgu (dogrulandi): #15'te kucuk model reddetme sirasinda var olmayan bir kaynak adi uretti
  ("combined_context.txt"). #14'te de reddetmeye gereksiz bir kaynak eki ekledi. Cevap icerigi her ikisinde
  de dogruydu; bu, kucuk modellerin "her cevapta kaynak ver" talimatini asiri genellemesinden kaynaklaniyor.
  Olasi iyilestirme: system prompt'a "reddederken kaynak gosterme" kurali eklemek.
