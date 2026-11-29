# SOURCES

All sources were fetched on **2026-11-29** (sandbox date). Tier: P = primary (the organisation or dataset that made the claim), S = secondary (reporting or reference work, needs a second look before upload). Pages that returned HTTP 403 to the fetcher (IEA, Berkeley Lab) are cited only through the reference work that quotes them and are marked S.

| # | Title | Publisher | URL | Published or updated | Retrieved | Tier | Supports |
|---|-------|-----------|-----|----------------------|-----------|------|----------|
| S1 | Elon Musk's xAI datacenter generating extra electricity illegally, regulator rules | The Guardian | https://www.theguardian.com/technology/2026/jan/15/elon-musk-xai-datacenter-memphis | 2026-01-15 | 2026-11-29 | S (top-tier reporting) | B1: Colossus 1 set up in 122 days in summer 2024; 150 MW at full capacity, "enough power to run 100,000 homes"; Colossus 2 has 59 generators (Mississippi Today), 18 temporary without air permits; EPA ruling on 2026-01-15 that portable or temporary turbines need air permits. B4: up to 35 portable turbines powered Colossus 1; nitrogen oxides cause cancer, asthma and other respiratory disease; activists say the site sits a few miles from historically Black neighborhoods and adds pollution to overburdened communities. |
| S2 | AI data centers (hub) and dataset `data_centers.csv` | Epoch AI | https://epoch.ai/data/data-centers , https://epoch.ai/data/data_centers/data_centers.csv | dataset updated 2026-11-27 | 2026-11-29 | P | B3: 99 data centers covered. Column sums computed by us from the CSV (`assets/_raw/dc.csv`, column "Current power (MW)", "Current H100 equivalents", "Current total capital cost (2025 USD billions)"): 15,453 MW (about 15.5 GW), 16,167,106 H100e (16.2 million), $585.4 billion. Largest by power: Colossus 2 (1,246 MW), Anthropic-Amazon New Carlisle (1,037 MW), OpenAI Stargate Abilene (824 MW). By country: United States 12,940 MW, Malaysia 1,251 MW, China 875 MW. CC BY. |
| S3 | New global AI computing capacity is doubling every 9 months | Epoch AI (Isabel Juniewicz, Josh You) | https://epoch.ai/data-insights/ai-computing-capacity-additions-doubling | 2026-10-29 | 2026-11-29 | P | B3: AI chip capacity added each quarter has grown about 2.5x per year since 2024, doubling about every 9 months. CC BY. |
| S4 | Anthropic's compute spending is increasing by 4x per year, outpacing OpenAI's 3x | Epoch AI (Josh You) | https://epoch.ai/data-insights/anthropic-openai-compute-spend-growth | 2026-11-18 | 2026-11-29 | P | B3: nearly $10 billion in Q3 2026 (Epoch table: $9,863M), up from $433 million in 2023. CC BY. |
| S5 | Global electricity generation more than doubled from 2000 to 2025 | U.S. Energy Information Administration, Today in Energy | https://www.eia.gov/todayinenergy/ | 2026-11-27 | 2026-11-29 | P | B4: world generated 31.8 trillion kWh in 2025 (15.1 trillion in 2000). Derived by us: 15,453 MW x 8,760 h = 135.4 TWh, which is 0.43% of 31,800 TWh (the "flat out" figure assumes every site runs at its full power all year, so it is an upper bound). |
| S6 | Almost 60% of primary energy used for electricity is lost to conversion and transmission | U.S. Energy Information Administration, Today in Energy | https://www.eia.gov/todayinenergy/ | 2026-11-25 | 2026-11-29 | P | B4: in 2025 the US used 34 quads of primary energy to deliver 14 quads of electricity sales; nearly 60% lost, about 95% of the losses in conversion (mostly heat from burning coal and gas). |
| S7 | Environmental impact of artificial intelligence | Wikipedia | https://en.wikipedia.org/wiki/Environmental_impact_of_artificial_intelligence | edited through 2026-11 | 2026-11-29 | S (reference work, quotes IEA and Berkeley Lab) | B4: IEA estimated data centres used about 415 TWh of electricity in 2024. B7: Berkeley Lab 2024 report, 66 billion litres direct water use across US data centers and 800 billion litres indirect (from electricity generation) in 2023. B5: TSMC reportedly used over 150,000 tons of water per day in Hsinchu City in 2024, about 10% of the city's supply (from the TSMC article below). |
| S8 | TSMC | Wikipedia | https://en.wikipedia.org/wiki/TSMC | edited through 2026-11 | 2026-11-29 | S | B5: "In 2024, TSMC reportedly consumed over 150,000 tons of water per day in Hsinchu City, approximately 10% of the city's water supply." |
| S9 | AI data center | Wikipedia | https://en.wikipedia.org/wiki/AI_data_center | edited through 2026-11 | 2026-11-29 | S | B3: Amazon New Carlisle, Indiana: seven data centers of about 30 planned, 2.2 GW. B4: utility upgrade costs typically fall on residential or smaller commercial customers. B6: HBM needs roughly three times the wafer capacity per bit of DDR5; Stargate to receive 900,000 DRAM wafers a month, about 40% of global DRAM production. B7: DOE 2024 report, 17 billion gallons a year, nearly 80 billion by 2028; Amazon pumped groundwater (dewatering) in New Carlisle and, as of June 2025, Indiana officials were investigating whether it caused dry wells; Desert Research Institute: 35% of Nevada's energy production could go to data centers by 2030 if all projects planned as of 2026 are built. B8: solar photovoltaic electricity at its lowest cost in history. |
| S10 | 2025 to present global memory supply shortage | Wikipedia (cites Reuters, Tom's Hardware, Kearney, IGN, TechRadar, CNBC) | https://en.wikipedia.org/wiki/2025%E2%80%93present_global_memory_supply_shortage | edited through 2026-11 | 2026-11-29 | S | B6: DRAM prices rose 172% through 2025; Akihabara shops limited memory purchases; HP Q1 2026 call, memory 35% of PC bill of materials, up from 15 to 18% the previous quarter; Gartner and IDC expect the PC market to shrink 10 to 11% in 2026; Valve Steam Machine released in June at $1,049, "our original goal for the price ... is no longer viable"; Google, Amazon, Microsoft and Meta placed open-ended orders (Reuters sources); Micron CEO expects the shortage through 2027 (2026-06-24); SK Hynix expects 2030 (Reuters, 2026-08-27). B8: Google TurboQuant announced 2026-03-24, 6x lower memory use in tested local LLMs, memory stocks fell, prices declined in following months but stayed inflated; Micron broke ground on a $9.3 billion memory fab on 2026-07-08, production expected Q3 2028. |
| S11 | Agentic inference capacity grew 4.6x in a year, versus 2.6x for compute capacity | Epoch AI | https://epoch.ai/data-insights | 2026-11-18 | 2026-11-29 | P | B5: inference capacity for agents grew 4.6x in a year, versus 2.6x for 8-bit compute capacity. CC BY. |
| S12 | Broadcom TPU compute shipments doubled from Q2 to Q3 2026, reaching 2 million H100-equivalents | Epoch AI (Venkat Somala, Josh You) | https://epoch.ai/data-insights | 2026-11-04 | 2026-11-29 | P | B5: unit volume up about 65% quarter over quarter to roughly 800,000 chips, compute output doubled to about 2 million H100e. CC BY. |
| S13 | Coding-agent spending by OpenAI researchers is doubling roughly every month | Epoch AI (Yafah Edelman, Luke Emberson) | https://epoch.ai/data-insights | 2026-10-05 | 2026-11-29 | P | B8: usage valued at API prices, recently doubling roughly every month (breakpoint fits). CC BY. |

## Claim-to-source map

| Beat | Spoken claim | Source |
|------|--------------|--------|
| 1 | 122 days, summer 2024, Memphis; 150 MW, 100,000 homes | S1 |
| 1 | 59 generators at the bigger site; EPA ruled in January that temporary turbines need an air permit | S1 |
| 3 | 99 sites; about 15.5 GW; Colossus 2 about 1,246 MW ("twelve hundred"); United States 12.9 GW, Malaysia 1.2, China under 1; $585 billion; 16 million H100e | S2 (computed) |
| 3 | New Carlisle: seven buildings, about thirty planned, 2.2 GW | S9 |
| 3 | capacity added per quarter doubles about every 9 months, 2.5x a year | S3 |
| 3 | Anthropic nearly $10 billion in a quarter, $433 million in 2023 | S4 |
| 4 | 135 TWh flat out, 31.8 trillion kWh, under half a percent | S2, S5 (arithmetic shown) |
| 4 | 415 TWh for every data center in 2024 | S7 (IEA via reference work) |
| 4 | nearly 60% lost making power | S6 |
| 4 | upgrade costs typically fall on homes and small businesses | S9 |
| 4 | up to 35 portable turbines at Colossus 1; nitrogen oxides and asthma; neighbors say air already overburdened | S1 |
| 5 | TSMC over 150,000 tons a day, about a tenth of the city's supply, reportedly | S8, S7 |
| 5 | Broadcom TPU compute doubled Q2 to Q3, 2 million H100e | S12 |
| 5 | inference capacity for agents 4.6x vs 2.6x raw | S11 |
| 6 | HBM about 3x the wafer per bit; Stargate up to 40% of DRAM, 900,000 wafers a month | S9, S10 |
| 6 | DRAM +172% in 2025; Tokyo purchase limits; HP 35%; open-ended orders; Gartner and IDC 10 to 11%; Steam Machine $1,049; Micron 2027, SK Hynix 2030 | S10 |
| 7 | 66 billion litres direct, 800 billion indirect, 2023 | S7 (Berkeley Lab via reference work) |
| 7 | 17 billion gallons a year, nearly 80 billion by 2028 | S9 (DOE via reference work) |
| 7 | Indiana groundwater and wells; Nevada 35% | S9 |
| 8 | TurboQuant 6x, stocks fell, prices eased but stayed high; Micron $9.3 billion fab, Q3 2028 | S10 |
| 8 | solar lowest cost in history | S9 |
| 8 | OpenAI researchers' coding-agent usage doubling roughly monthly | S13 |

## Unverified or time-sensitive

- IEA and Berkeley Lab numbers (415 TWh, 66 and 800 billion litres) are cited through Wikipedia because both sites returned 403 to the fetcher. Check the originals before upload.
- The Wikipedia pages for the memory shortage and AI data centers change often. The numbers above are as read on 2026-11-29.
- The 135 TWh figure is a ceiling (every site at full power for 8,760 hours) built from Epoch's "current power" column. The 0.4% share is therefore an upper bound for these 99 sites, and it excludes data centers Epoch does not cover. The film says "flat out" and "under half a percent".
- Epoch's database lists Colossus 1 at 340 MW. The Guardian says 150 MW at full capacity. The film uses the Guardian figure for Colossus 1 and Epoch's for Colossus 2, each attributed on screen.
- The "cost typically falls on homes" claim is a general statement from the reference work, not a measurement for any one utility.
- Efficiency leading to more use (the closing argument) is an interpretation, supported only by the Epoch coding-agent trend. The script presents it as such.
