<!-- Ran the baseline at k=3, 4 and 6. Then read every MISS by hand and wrote down why -->

======= k=4 =======

result:
c1000_o150 k=4 hit_rate=0.75 mrr=0.45

HIT  q01 rank 4 - Which Licensees must be onboarded in the first phase of UAE open finance?
HIT  q02 rank 3 - What minimum paid-up capital must an Open Finance Provider hold to get a licence?
HIT  q03 rank 2 - How long must an Open Finance Provider keep its records?
HIT  q04 rank 2 - Within how many days must a Data Holder register under the Trust Framework after approval?
MISS q05 Is screen scraping or data extraction allowed to access customer data under the open finance rules?
HIT  q06 rank 3 - What is the maximum validity period for consent to a recurring transaction?
MISS q07 Where must Open Finance Providers store data related to open finance services?
HIT  q08 rank 1 - How much fully paid-up capital must the API Hub maintain?
HIT  q09 rank 2 - Within what period must the Central Bank decide on a licence application?
HIT  q10 rank 1 - Under the PCI DSS quick reference guide, how often must external vulnerability scans be performed?
MISS q11 Who must have a unique ID under PCI DSS?
HIT  q12 rank 1 - What CVSS score or higher causes an external scan to fail?
MISS q13 Does using a PCI DSS compliant third-party service provider make a merchant compliant?
HIT  q14 rank 4 - Must stored Primary Account Numbers be unreadable under PCI DSS?
HIT  q15 rank 1 - When must a payment service provider apply strong customer authentication under PSD2?
HIT  q16 rank 2 - What is strong customer authentication under PSD2?

Q05
analysis: Retrieval miss, and the gold snippet is in Article 15(2) on uae_open_finance p.18 ("No Person shall engage in data scraping, or any other similar data extraction activity"). The question says "screen scraping", which does not appear in the text, and the top 6 returns are general personal-data and consent passages. This is a vocabulary mismatch. Test by rephrasing the query with "data scraping" and checking whether the chunk moves into the top 4.

Q07
analysis: Ranking miss. The gold snippet is Article 22(11) on uae_open_finance p.25 ("must store all data relating to Open Finance Services within the State"). It is not in the top 4 but is at rank 5 at k=6. It competes with several general records and reporting chunks (Articles 13, 14, 17) that share vocabulary about records and data. A chunk-size change may separate it.

Q11
analysis: Not a ranking miss in the usual sense. The top chunk is pci_dss_qrg p.30 (score 0.657), which covers the Requirement 8 body text, but the gold snippet is a sidebar sentence ("Every user with access to the cardholder data environment must have a unique ID"). The sidebar sits in a different chunk from the body text, and that chunk is not in the top 6. Likely cause: extraction order. Not yet confirmed. Verify by searching the ingested chunks for "Every user with access" and checking which chunk contains it.

Q13
analysis: Same pattern as Q11. The topic is retrieved (pci_dss_qrg p.16 at rank 2, p.17 at rank 4, both on TPSP responsibilities), but the gold snippet ("does not make a customer PCI DSS compliant") comes from a sidebar on p.16, which lands in a chunk that is not returned. Not yet confirmed. Verify the same way as Q11.

======= k=3 =======

result:
c1000_o150 k=3 hit_rate=0.62 mrr=0.42

MISS q01 Which Licensees must be onboarded in the first phase of UAE open finance?
HIT  q02 rank 3 - What minimum paid-up capital must an Open Finance Provider hold to get a licence?
HIT  q03 rank 2 - How long must an Open Finance Provider keep its records?
HIT  q04 rank 2 - Within how many days must a Data Holder register under the Trust Framework after approval?
MISS q05 Is screen scraping or data extraction allowed to access customer data under the open finance rules?
HIT  q06 rank 3 - What is the maximum validity period for consent to a recurring transaction?
MISS q07 Where must Open Finance Providers store data related to open finance services?
HIT  q08 rank 1 - How much fully paid-up capital must the API Hub maintain?
HIT  q09 rank 2 - Within what period must the Central Bank decide on a licence application?
HIT  q10 rank 1 - Under the PCI DSS quick reference guide, how often must external vulnerability scans be performed?
MISS q11 Who must have a unique ID under PCI DSS?
HIT  q12 rank 1 - What CVSS score or higher causes an external scan to fail?
MISS q13 Does using a PCI DSS compliant third-party service provider make a merchant compliant?
MISS q14 Must stored Primary Account Numbers be unreadable under PCI DSS?
HIT  q15 rank 1 - When must a payment service provider apply strong customer authentication under PSD2?
HIT  q16 rank 2 - What is strong customer authentication under PSD2?
c1000_o150 k=3 hit_rate=0.62 mrr=0.42

Q01
analysis: Ranking miss. The gold snippet ("The first phase will include all Banks, including branches of foreign") is in the body text of uae_open_finance p.2. It is rank 4 at k=4, so it sits just outside the top 3. It competes with the Licensee list on p.1 and p.2, which covers the same entities.

Q05
analysis: Same as the k=4 analysis. Vocabulary mismatch ("screen scraping" vs "data scraping"); the gold text (Article 15(2), p.18) is not in the top 3.

Q07
analysis: Same as the k=4 analysis. Ranking miss; the gold text (Article 22(11), p.25) is at rank 5 at k=6 and outside the top 3.

Q11
analysis: Same as the k=4 analysis. Sidebar text on pci_dss_qrg p.30 is not in the returned chunks, though the body chunk on the same page ranks first.

Q13
analysis: Same as the k=4 analysis. Sidebar text on pci_dss_qrg p.16 is not in the returned chunks; the TPSP topic is retrieved.

Q14
analysis: Ranking miss. The gold snippet ("it is crucial to render it unreadable") is body text on uae... no, pci_dss_qrg p.25 (Requirement 3). It is at rank 4 at k=4 and k=6, so it is just outside the top 3.

======= k=6 =======

result:
c1000_o150 k=6 hit_rate=0.81 mrr=0.46

HIT  q01 rank 4 - Which Licensees must be onboarded in the first phase of UAE open finance?
HIT  q02 rank 3 - What minimum paid-up capital must an Open Finance Provider hold to get a licence?
HIT  q03 rank 2 - How long must an Open Finance Provider keep its records?
HIT  q04 rank 2 - Within how many days must a Data Holder register under the Trust Framework after approval?
MISS q05 Is screen scraping or data extraction allowed to access customer data under the open finance rules?
HIT  q06 rank 3 - What is the maximum validity period for consent to a recurring transaction?
HIT  q07 rank 5 - Where must Open Finance Providers store data related to open finance services?
HIT  q08 rank 1 - How much fully paid-up capital must the API Hub maintain?
HIT  q09 rank 2 - Within what period must the Central Bank decide on a licence application?
HIT  q10 rank 1 - Under the PCI DSS quick reference guide, how often must external vulnerability scans be performed?
MISS q11 Who must have a unique ID under PCI DSS?
HIT  q12 rank 1 - What CVSS score or higher causes an external scan to fail?
MISS q13 Does using a PCI DSS compliant third-party service provider make a merchant compliant?
HIT  q14 rank 4 - Must stored Primary Account Numbers be unreadable under PCI DSS?
HIT  q15 rank 1 - When must a payment service provider apply strong customer authentication under PSD2?
HIT  q16 rank 2 - What is strong customer authentication under PSD2?

Q05
analysis: Still a miss at k=6, so this is not a ranking problem at this depth. The rule is not in the top 6 chunks. Vocabulary mismatch is the likely cause.

Q11
analysis: Still a miss at k=6. The body chunk ranks first, so the sidebar sentence is most likely in a neighbouring chunk.

Q13
analysis: Still a miss at k=6. The TPSP topic is retrieved, but the exact sentence is not. Same likely cause as Q11.

======= Summary =======

Hit rate: 0.75 at k=4, 0.62 at k=3, 0.81 at k=6. With 16 answerable questions, one question is 6.25 points, so differences of one question are not meaningful.

Misses fall into three groups:
1. Ranking (fixable by tuning): Q01, Q07, Q14. Each is found at rank 4 or 5, just outside the top 3.
2. Sidebar or extraction (fix the ingestion, not the retrieval): Q11, Q13. The topic is retrieved, but the gold sentence is in a chunk that is not returned.
3. Vocabulary (fix the query or the eval wording): Q05.


<!-- todo: -->
Next: run the Step 11 chunk-size experiment against groups 1 and 2, and verify the sidebar hypothesis before writing it up as a finding.