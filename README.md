# Climate Adaptation Finance w/ ND-GAIN Index (ONGOING PROJECT - Preliminary Results)

## Abstract
Climate change is one of the most important cause areas to tackle. International adaptation finance plays an especially important role, helping the countries most at risk withstand potential adverse effects. However, although the quantity of adaptation is growing, it still is unclear whether the aid given is truly useful for the recipient country, in a sufficient quantity in the relevant sectors. Looking into OECD adaptation finance data (2020-24) with ND-GAIN index as a measure of vulnerability, and using regression analysis, Shannon entropy, cosine similarity, and the Revealed Comparative Advantage (RCA) index, the project investigates the relationship between vulnerability and finance quantity, as well as the distribution of received packages across sectors. Preliminary findings show positive relationships between vulnerability and finance received per capita, and vulnerability and portfolio 'diversity'. There is, however, limited evidence of relationships between vulnerability and sector share for specific sectors. Furthr research includes investigating specific case studies, and trying to establish more strongly whether finance is truly tailored to the recipient country.


## Literature Review

### Existing shortcomings with international adaptation finance
- Whilst the total quantity is rising, a further 16% average annual increase is needed to reach the commitment to double the amount from 2019-25 (Canales and Savvidou, 2023).
- Funding also struggles to reach local communities, with a noted lack of local finance, despite local communites bearing much of climate change's impact (IIED, 2025). Notably only 66% of allocated funds successfully disbursed between 2017 and 2021 (Canales and Savvidou, 2023).

### Vulnerability is not aligned with distribution of funds, other factors include:
- Administrative connectivity, including geographic/intstitutional biases (Saunders, 2019).
- Higher levels of good governance (Garschagen and Doshi, 2022).
- Strategic importance (Saunders, 2019)
These factors suggest that adaptation finance is not solely influenced by environmental/more equitable considerations - something which must surely be investigated further.

### [Vulnerability itself is difficult to quantify]
- ND-GAIN is often used as a measure for vulnerability in the field, though it was originally designed for analytical, rather than operational usage (Robinson et al.,2023)
- Whether this has an extended impact towards actual allocation of finance remains unclear.

### Research Gap
- Given there is a growing quantity of finance, but the field is clearly imperfect, can we quantify how useful this is?
- Data on a local level is hard to source, but looking at sectoral distribution could provide a potential proxy for assessing whether the aid package is 'tailored' for the recipient country (and its specific climate vulnerabilities).

## Research Question and Initial Hypotheses

**Overall Question:** Does international climate adaptation finance reach the most climate vulnerable nations, in a way that reflects their specific vulnerabilities?

### Hypothesis 1
- Countries with greater climate vulnerability receive greater finance per capita.

### (Hypothesis 2 - *less strictly relevant to overall research question*)
- Countries with greater climate readiness receive greater finance per capita.

### Hypothesis 3
- Countries with greater climate vulnerability receive a greater proportion of their aid to specific sectors.

### Hypothesis 4
- Countries with greater climate vulnerability have decreased sectoral diversity
- Compared to each other, countries with greater climate vulnerability have less similar aid distributions across sectors.

### Hypothesis 5
- Countries with greater climate vulnerability are relatively more specialised in their reception of finance in specific sectors.

## Data Sources

- **OECD (2020-24):** [RioMarkers: Aid (ODA) activities targeting global environmental objectives](https://data-explorer.oecd.org/vis?lc=en&tm=rio%20markers&pg=0&snb=1&df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_RIOMRKR%40DF_RIOMARKERS&df[ag]=OECD.DCD.FSD&df[vs]=1.7&dq=DAC_EC..1000..2.10...Q._T..&lom=LASTNPERIODS&lo=2&to[TIME_PERIOD]=false)  
  Source of adaptation finance data, including sectoral allocations (OECD, 2020-24).

- **ND-GAIN (2022):** [ND-GAIN Country Index](https://gain.nd.edu/our-work/country-index/)  
  Source of country-level climate vulnerability and adaptation readiness scores (ND-GAIN, 2022).

- **World Bank (2022):** [World Development Indicators](https://databank.worldbank.org/source/world-development-indicators)  
  Source of supplementary country-level population data (World Bank, 2022).

## Research Pipeline

1. Data Sourcing

- For international adaptation finance data from OECD RioMarkers, a 5-year span from 2020-2024 was taken, reducing sensitivity to fluctuations (considering the potential for a single large deal in a given year to skew the data).
- As a result, ND-GAIN and population data was taken from 2022, as the middle of the timeframe.
- COVID-19 had insignificant effects on ND-GAIN Vulnerability (considering pre-COVID to 2022/3); whilst there was some impact on Readiness for the countries at the bottom of the scale, the overall ranking of countries saw no significant shifts as a result of COVID.

2. Data Preprocessing

- Merged OECD, ND_GAIN and population datasets into a 'master_data.csv', aggregating for total finance per recipient country; and then per sector in the separate dataset 'sector_finance.csv'.
- Only finance activities where adaptation was the principal objective were taken (given the score 2), to focus on intentional adaptation finance.
- Raw OECD data contained double-counting of sub-sectors and overall sectors; made sure to remove duplicates and sorted out into 8 sectors using given DAC sector codes.
- Sectors used: Water supply and sanitation; Energy; Agriculture, Forestry & Fishing; General Environment Protection; Multisector; Other Social Infrastructure and Services (incl. population policies, government and civil society, education, health); Other Economic Infrastructure Services & Production (incl. transport and storage, communications, banking and financial services, trade policies and regulation, tourism, industry); and Other Sectors not yet included. Sectors were combined if their individual shares were comparatively small (given many sectors aren't particularly related to climate adaptation).
- Conducted robustness checks on sector share sums (adding to 1).

3. Data Analysis

- **H1/H2:** Plotted adaptation finance per capita against climate vulnerability/readiness. Used a log scale in the visualisation for adaptation finance as it is strongly positively skewed. Conducted simple linear regression analysis to establish whether a relationship existed. In here, as with all further analysis, filtered out countries with zero finance data, for a simpler preliminary investigation among recipients of aid.
- **H3:** Plotted share of adaptation finance against climate vulnerability, therefore looking at the sector composition (rather than absolute quantity). Conducted separate simple linear regression analysws for each sector to establish any relationships.
- **H4:** Shannon Entropy used to calculate diversity of an individual aid portfolio across different sectors. Here, zero finance in a specific sector was treated as zero, as it makes no effect on the overall Shannon entropy.Then, plotted vulnerability against a recipient country's entropy value and conducted a simple linear regression analysis. For each country and their received aid portfolio, also created a matrix of country x sector, to calculate cosine distance between pairs of vectors for two recipient countries.  Then, compared average Q1 (lowest vulnerability) pairwise distances w/ Q4 (highest vulnerability), and w/in quartiles. This aimed to investigate the relationship of the actual distribution of sector shares varied with climate vulnerability. Q2 and Q3 were not used, to focus on contrast between extremes. Continuous vulnerability was avoided, as then average cosine distance would be computed including countries with similar and dissimilar vulnerability (therefore measures uniqueness of an individual country rather than a degree of vulnerability). Performed robustness checks against any duplicate country-sector observations. Ran a quartile permutation test of 5000 iterations comparing average distance w/in Q4 against w/in Q1 to test whether any observed difference is statistically significant. This was directional, seeing whether Q4 distance > Q1 distance.
- **H5:** For each sector, calculated each recipient country's Revealed Comparative Advantage (RCA) - a tool more commonly used in international trade. As raw RCA strongly positively skewed, took log values before performing sector-specific OLS regressions, against vulnerability to reveal whether countries over- or under-indexed specific sectors. Adjusted resulting p-values with Benjamini-Hochberg procedure, since tested across multiple sectors, to control false discovery rate. Additionally, calculated mean RCA and so the percentage of countries w/in a specific vulnerability quartile over- or under-indexing. Compared to H4, this therefore looked more specifically at the change in the share for individual sectors.

## Preliminary Findings

1. There is a statistically significant positive relationship between the amount of adaptation finance per capita and climate vulnerability for a given recipient country (slope = 3.4590, p = 9.2233e-04). A 0.1 increase in ND-GAIN vulnerability was associated with a 2.22x change in Finance per Capita. However, vulnerability explained only a limited proportion of the variation (R^2 = 0.0801). [View figure](output/h1_vulnerability.png)

2. There is a statistically significant positive relationship between the amount of adaptation finance per capita and climate readiness for a given recipient country (slope = 1.8422, p = 3.5866e-02). This is notably a weaker relationship than vulnerability. A 0.1 increase in ND-GAIN readiness was associated with a 1.53x change in Finance per Capita. A low R^2 value (R^2 = 0.0329) indicates readiness also explained relatively little variation in the finance received. [View figure](output/h2_readiness.png)

3. Of all the separate linear regressions performed, only 'Other Social' showed a statistically significant positive relationship between climate vulnerability and share of country's adaptation finance allocated to the sector (p = 0.0135). The remaining 7 sectors showed no statistically significant relationships (p < 0.05). Small R^2 values also showed limited influence on variation. N.B. These haven't been adjusted yet for multiple testing. [View figure](output/h3_sectors.png)

| Sector | Slope | R² | p-value |
|:---|---:|---:|---:|
| Water & Sanitation | -0.4768 | 0.0249 | 0.0935 |
| Energy | -0.0671 | 0.0015 | 0.6947 |
| Agriculture | +0.4137 | 0.0191 | 0.1199 |
| Environment | -0.3777 | 0.0167 | 0.1478 |
| Multisector | +0.0465 | 0.0003 | 0.8369 |
| Other Social | +0.3600 | 0.0482 | 0.0135 |
| Other Economic | -0.1884 | 0.0115 | 0.3061 |
| Other | +0.1119 | 0.0111 | 0.2881 |

4. Contrary to my initial hypotheses, a statistically significant positive correlation was found between climate vulnerability and Shannon entropy (slope = 1.407,0, p = 3.2970e-03, R^2 = 0.0636). This means that greater vulnerability typically means higher diversity in terms of the sector shares, for their received aid packages. Additionally, the average cosine distance w/in  the least vulnerable quartile, Q1 was greater than w/in the most vulnerable quartile, Q4, (0.5867 compared to 0.4196), indicating that countries with greater vulnerability have more similar portfolios. Comparing Q1 and Q4, the cosine distance was 0.5280, which follows the idea that as you look at less vulnerable countries, the sector shares are more unique. The permutation p-value of 0.996 fouond almost no support for my original (seemingly mistaken) hypothesis - that Q4 distance > Q1 distancce. Combined, the entropy and cosine distance suggest more vulnerable countries receive more diverse portfolios, which are at the same time more similar to each other. [View figure](output/h4_entropy.png)

5. Of the 8 sectors, only 'Other' found a statistically significant (positive) relationship for the log-transformed RCA and climate vulnerability, after Benjamini-Hochberg correction (slope = 3.2409, adjusted p = 0.0284). 'Agriculture' and 'Other Social' were significant before correction, but not < 0.05 after. On the other hand, comparing quartiles revealed 'Other Social' increased from 0.61 to 1.46 (Q1 to Q4), whilst 'Other' peaked in Q3 at 1.02. Overall, results suggest that there is likely limited relationship between climate vulnerability and the distribution of specific sectors. [View figure](output/h5_rca.png)

| Sector | n | Slope | R² | p-value | Adjusted p |
|:---|---:|---:|---:|---:|---:|
| Water & Sanitation | 114 | -0.3326 | 0.0008 | 0.7605 | 0.8692 |
| Energy | 108 | -0.4734 | 0.0010 | 0.7497 | 0.8692 |
| Agriculture | 128 | +1.4525 | 0.0305 | 0.0487 | 0.1299 |
| Environment | 127 | -0.3022 | 0.0017 | 0.6416 | 0.8692 |
| Multisector | 128 | +1.4832 | 0.0203 | 0.1082 | 0.2165 |
| Other Social | 126 | +2.6178 | 0.0402 | 0.0244 | 0.0975 |
| Other Economic | 93 | +0.0660 | 0.0000 | 0.9638 | 0.9638 |
| Other | 104 | +3.2409 | 0.0804 | 0.0035 | 0.0284 |

| Sector | Q1 (Least) | Q2 | Q3 | Q4 (Most) |
|:---|---:|---:|---:|---:|
| Water & Sanitation | 0.83 | 0.63 | 0.74 | 0.55 |
| Energy | 0.98 | 0.37 | 1.59 | 0.32 |
| Agriculture | 0.92 | 1.64 | 1.26 | 1.40 |
| Environment | 1.93 | 1.30 | 1.48 | 1.36 |
| Multisector | 0.89 | 0.86 | 0.77 | 1.07 |
| Other Social | 0.61 | 1.14 | 1.06 | 1.46 |
| Other Economic | 1.06 | 1.10 | 0.42 | 0.64 |
| Other | 0.62 | 0.50 | 1.02 | 0.92 |

*RCA > 1 indicates over-indexing compared to global average; RCA < 1 indicates under-indexing*



## Next Steps

- A potential interpretation of H3/5 is that recipient countries do not consistently receive packages tailored to their needs. Whilst H4 suggests there is some difference in the overall portfolio shares, this may (in an extreme interpretation) show that there is a 'package' given to all the most vulnerable countries, whereas the less vulnerable ones receive funding in more targeted areas. This would need to be investigated further, including with specific case studies.
- Also, sectors currently used are the given DAC sector hierarchy, though this could be adapted better for specifically climate adaptation.
- Additionally, this preliminary analysis only investigates countries receiving some finance. Another dimension would be something along the lines of probability to receive any financial aid given a specific vulnerability range.
- A deeper analysis could also differentiate between commitments and disbursements.

## References

### Papers

- Canales, N. and Savvidou, G. (2023). [Three major gaps in climate adaptation finance for developing countries](https://www.sei.org/perspectives/three-major-gaps-in-climate-adaptation-finance-for-developing-countries/). Stockholm Environment Institute.

- Saunders, N. (2019). [Climate change adaptation finance: are the most vulnerable nations prioritised?](https://www.sei.org/publications/climate-adaptation-finance-vulnerable-nations/). Stockholm Environment Institute Working Paper.

- Poon, J.P.H., Robinson, S. and Peng, P. (2025). [Financial exclusion: how climate intermediary networks shape uneven access to global climate finance](https://doi.org/10.1080/2833115X.2025.2559380). *Finance and Space*, 2(1), pp. 355–373.

- Garschagen, M. and Doshi, D. (2022). [Does funds-based adaptation finance reach the most vulnerable countries?](https://doi.org/10.1016/j.gloenvcha.2021.102450). *Global Environmental Change*, 73, 102450.

- Robinson, S.A., Roberts, J.T., Weikmans, R. and Falzon, D. (2023). [Vulnerability-based allocations in loss and damage finance](https://doi.org/10.1038/s41558-023-01809-y). *Nature Climate Change*, 13, pp. 1055–1062.

- International Institute for Environment and Development (IIED) (2025). [Climate finance not reaching the local level](https://www.iied.org/climate-finance-not-reaching-local-level).

### Data Sources

- Organisation for Economic Co-operation and Development (OECD) (2024). [RioMarkers: Aid (ODA) activities targeting global environmental objectives](https://data-explorer.oecd.org/vis?lc=en&tm=rio%20markers&pg=0&snb=1&df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_RIOMRKR%40DF_RIOMARKERS&df[ag]=OECD.DCD.FSD&df[vs]=1.7&dq=DAC_EC..1000..2.10...Q._T..&lom=LASTNPERIODS&lo=2&to[TIME_PERIOD]=false). OECD Data Explorer. *N.B. Not included in data/raw/ since exceeded file size limit. Available on request*

- Notre Dame Global Adaptation Initiative (ND-GAIN) (2022). [ND-GAIN Country Index](https://gain.nd.edu/our-work/country-index/). University of Notre Dame.

- World Bank (2022). [World Development Indicators](https://databank.worldbank.org/source/world-development-indicators). World Bank DataBank.