"""Capital-flow relationship database for AI Supply Chain Pulse 2.2.

One record per disclosed relationship. Amounts in US$ billions. Direction: money or a
commitment runs from `src` to `dst` (investor to investee, customer to supplier,
guarantor to the party whose obligation is guaranteed, lender to borrower).

Evidence classes
  filed      the amount and terms appear in an SEC filing or a definitive agreement announced by a party
  announced  announced by a party, but non-binding, a term sheet, or terms not final
  reported   from press reports or KauserOS project notes, not confirmed by a party in a source we read
  inferred   KauserOS inference from disclosures where the counterparty is not named

Patterns (what the structure is, not a verdict)
  vendor-financing   the financier also sells to the counterparty, so part of the money can return as its revenue
  credit-support     a guarantee or backstop of someone else's obligation
  strategic-equity   an equity stake in a supplier or partner, with no sale back to the investor in the same deal
  commercial         a customer contract or lease
  jv                 a joint venture or SPV that keeps debt off a sponsor's balance sheet
"""
import json, sys

R = []


def rel(id, src, dst, typ, amt, date, ev, pattern, title, url, note, status="active", loop=None, overlap=None,
        amt_note=None):
    R.append(dict(id=id, src=src, dst=dst, type=typ, amt=amt, amtNote=amt_note, date=date, ev=ev, pattern=pattern,
                  status=status, loop=loop, overlap=overlap, src_title=title, url=url, note=note))


S1 = "KauserOS project notes on the Anthropic S-1, 26 to 27 Oct 2026"
NVQ = "https://www.sec.gov/Archives/edgar/data/1045810/000104581026000075/nvda-20260726.htm"

# ---- NVIDIA and OpenAI
rel("R01", "NVDA", "OPENAI", "equity", 30.0, "2026-02-27", "announced", "vendor-financing",
    "TechCrunch: OpenAI raises $110B", "https://techcrunch.com/2026/02/27/openai-raises-110b-in-one-of-the-largest-private-funding-rounds-in-history/",
    "Equity in OpenAI's $110bn round at a $730bn pre-money value. OpenAI is a large buyer of NVIDIA systems, directly and through clouds.",
    loop="L1")
rel("R02", "NVDA", "OPENAI", "equity", 100.0, "2025-09-22", "announced", "vendor-financing",
    "NVIDIA newsroom: OpenAI and NVIDIA partnership", "https://nvidianews.nvidia.com/news/openai-and-nvidia-announce-strategic-partnership-to-deploy-10gw-of-nvidia-systems",
    "Letter of intent to invest up to $100bn progressively as each gigawatt deploys. Replaced by the $30bn equity investment in February 2026.",
    status="superseded", loop="L1", overlap="R01", amt_note="up to")
rel("R03", "OPENAI", "NVDA", "purchase", None, "2025-09-22", "announced", "commercial",
    "NVIDIA newsroom: OpenAI and NVIDIA partnership", "https://nvidianews.nvidia.com/news/openai-and-nvidia-announce-strategic-partnership-to-deploy-10gw-of-nvidia-systems",
    "At least 10 GW of NVIDIA systems for OpenAI, first gigawatt on Vera Rubin in H2 2026. Value not disclosed.", loop="L1")
rel("R04", "NVDA", "SBENERGY", "guarantee", 105.0, "2026-08", "filed", "credit-support",
    "NVIDIA 10-Q, quarter to 26 Jul 2026", NVQ,
    "Guarantees capped at $105bn for SB Energy's Ohio campus, leased to an OpenAI affiliate for 20 years. Signed after the quarter end. NVIDIA carries the guarantee, not the asset.",
    loop="L1", amt_note="up to")
# ---- AMD and OpenAI
rel("R05", "AMD", "OPENAI", "warrant", None, "2025-10-06", "filed", "vendor-financing",
    "AMD newsroom: AMD and OpenAI 6 GW agreement", "https://newsroom.amd.com/news/amd-and-openai-announce-strategic-partnership-to-d/",
    "Warrant for up to 160 million AMD shares at $0.01, about 10% of AMD, vesting with deployment and share-price milestones.",
    loop="L2", amt_note="160m shares")
rel("R06", "OPENAI", "AMD", "purchase", None, "2025-10-06", "filed", "commercial",
    "OpenAI: AMD strategic partnership", "https://openai.com/index/openai-amd-strategic-partnership",
    "6 GW of AMD Instinct GPUs over several generations, first 1 GW of MI450 from H2 2026. AMD put the value at tens of billions of dollars.",
    loop="L2")
# ---- Broadcom and OpenAI
rel("R07", "OPENAI", "AVGO", "purchase", None, "2025-10-13", "announced", "commercial",
    "OpenAI: Broadcom strategic collaboration", "https://openai.com/index/openai-and-broadcom-announce-strategic-collaboration/",
    "Term sheet for 10 GW of OpenAI-designed accelerators and Broadcom networking racks, 2026 to 2029. Value not disclosed.")
# ---- Oracle and OpenAI
rel("R08", "OPENAI", "ORCL", "purchase", 300.0, "2025-09-10", "reported", "commercial",
    "Tom's Hardware, citing the WSJ", "https://www.tomshardware.com/tech-industry/openai-signs-contract-to-buy-usd300-billion-worth-of-oracle-computing-power-over-the-next-five-years-company-needs-4-5-gigawatts-of-power-enough-to-power-four-million-homes",
    "About $300bn of compute over roughly five years from 2027, 4.5 GW. Oracle's August 2026 10-Q puts remaining performance obligations at $664bn; KauserOS estimates about half is OpenAI. That estimate overlaps this contract and is not added.")
# ---- Microsoft and OpenAI
rel("R09", "MSFT", "OPENAI", "equity", 13.8, "2025-10-28", "filed", "vendor-financing",
    "Microsoft: next chapter of the Microsoft and OpenAI partnership", "https://blogs.microsoft.com/blog/2025/10/28/the-next-chapter-of-the-microsoft-openai-partnership/",
    "About 27% of OpenAI Group PBC after the recapitalisation, valued near $135bn. $13.8bn invested (NBC). Microsoft's Mar-26 10-Q shows a $13bn funding commitment, $11.8bn funded.",
    loop="L3")
rel("R10", "OPENAI", "MSFT", "purchase", 250.0, "2025-10-28", "filed", "commercial",
    "Microsoft: next chapter of the Microsoft and OpenAI partnership", "https://blogs.microsoft.com/blog/2025/10/28/the-next-chapter-of-the-microsoft-openai-partnership/",
    "OpenAI contracted to buy an incremental $250bn of Azure services.", loop="L3")
# ---- Amazon and OpenAI
rel("R11", "OPENAI", "AMZN", "purchase", 38.0, "2025-11-03", "filed", "commercial",
    "Amazon: AWS and OpenAI partnership", "https://www.aboutamazon.com/news/aws/aws-open-ai-workloads-compute-infrastructure",
    "Seven-year AWS compute agreement on NVIDIA GPUs.", loop="L4")
rel("R12", "OPENAI", "AMZN", "purchase", 100.0, "2026-02-27", "announced", "commercial",
    "TechCrunch: OpenAI raises $110B", "https://techcrunch.com/2026/02/27/openai-raises-110b-in-one-of-the-largest-private-funding-rounds-in-history/",
    "Expansion of the AWS compute agreement by $100bn, announced with Amazon's equity investment.", loop="L4")
rel("R13", "AMZN", "OPENAI", "equity", 50.0, "2026-02-27", "announced", "vendor-financing",
    "TechCrunch: OpenAI raises $110B", "https://techcrunch.com/2026/02/27/openai-raises-110b-in-one-of-the-largest-private-funding-rounds-in-history/",
    "Equity in the same round as the AWS expansion.", loop="L4")
rel("R14", "SOFTBANK", "OPENAI", "equity", 30.0, "2026-02-27", "announced", "strategic-equity",
    "TechCrunch: OpenAI raises $110B", "https://techcrunch.com/2026/02/27/openai-raises-110b-in-one-of-the-largest-private-funding-rounds-in-history/",
    "SoftBank equity in the February 2026 round. SB Energy, the SoftBank affiliate, owns the Ohio campus NVIDIA guarantees.")
# ---- CoreWeave
rel("R15", "OPENAI", "CRWV", "purchase", 22.4, "2025-09-25", "filed", "commercial",
    "CoreWeave IR: expanded agreement with OpenAI", "https://investors.coreweave.com/news/news-details/2025/CoreWeave-Expands-Agreement-with-OpenAI-by-up-to-6-5B/default.aspx",
    "Three contracts: up to $11.9bn (Mar 2025), $4bn (May 2025), $6.5bn (Sep 2025).", amt_note="up to")
rel("R16", "NVDA", "CRWV", "backstop", 6.3, "2025-09-15", "filed", "vendor-financing",
    "Reuters via The Star: CoreWeave and NVIDIA $6.3bn order", "https://www.thestar.com.my/tech/tech-news/2025/09/15/coreweave-nvidia-sign-new-63-billion-deal-for-cloud-computing-capacity",
    "NVIDIA must buy any CoreWeave capacity left unsold, to 13 April 2032. CoreWeave buys NVIDIA GPUs, so NVIDIA is shareholder, supplier and backstop customer.",
    loop="L5")
rel("R17", "NVDA", "CRWV", "equity", 2.0, "2026-01-26", "filed", "vendor-financing",
    "NVIDIA newsroom: NVIDIA and CoreWeave", "https://nvidianews.nvidia.com/news/nvidia-and-coreweave-strengthen-collaboration-to-accelerate-buildout-of-ai-factories",
    "Class A stock bought at $87.20 a share, on top of NVIDIA's earlier stake.", loop="L5")
rel("R18", "CRWV", "NVDA", "purchase", None, "2026-01-26", "inferred", "commercial",
    "NVIDIA newsroom: NVIDIA and CoreWeave", "https://nvidianews.nvidia.com/news/nvidia-and-coreweave-strengthen-collaboration-to-accelerate-buildout-of-ai-factories",
    "CoreWeave deploys multiple NVIDIA generations. Purchase value not disclosed per counterparty.", loop="L5")
rel("R19", "META", "CRWV", "purchase", 14.2, "2025-09-30", "filed", "commercial",
    "Reuters via Yahoo: CoreWeave and Meta", "https://finance.yahoo.com/news/coreweave-signs-14-billion-ai-124208188.html",
    "Payments through 14 Dec 2031, option to expand through 2032 (8-K).")
rel("R20", "CRWV", "APLD", "lease", 11.0, "2025-09-11", "filed", "commercial",
    "StreetInsider: Applied Digital 150 MW lease with CoreWeave", "https://www.streetinsider.com/Basic+Content/Applied+Digital+finalizes+150MW+lease+expansion+with+CoreWeave/25272904.html",
    "Three 15-year leases, 400 MW at Polaris Forge 1. About $11bn of contracted lease revenue.")
# ---- Nebius
rel("R21", "MSFT", "NBIS", "purchase", 17.4, "2025-09-08", "filed", "commercial",
    "Nasdaq: Nebius and Microsoft", "https://www.nasdaq.com/articles/nebius-shares-soar-us-174-billion-microsoft-ai-deal",
    "Five-year GPU capacity agreement from Vineland, NJ. Up to $19.4bn with options (6-K).")
rel("R22", "META", "NBIS", "purchase", 3.0, "2025-11-11", "filed", "commercial",
    "DatacenterDynamics: Nebius and Meta $3bn", "https://www.datacenterdynamics.com/en/news/nebius-signs-3bn-deal-with-meta-says-current-available-capacity-is-sold-out-as-it-targets-25gw-by-end-of-2026/",
    "Five-year AI infrastructure agreement.")
rel("R23", "META", "NBIS", "purchase", 27.0, "2026-03-16", "filed", "commercial",
    "Reuters via Yahoo: Nebius and Meta up to $27bn", "https://finance.yahoo.com/news/nebius-signs-ai-capacity-deal-100907683.html",
    "$12bn of dedicated capacity from early 2027, plus up to $15bn of planned capacity Meta buys if no one else does. The $15bn works like a backstop.",
    amt_note="up to")
rel("R24", "NVDA", "NBIS", "equity", 2.0, "2026-03-11", "filed", "vendor-financing",
    "NVIDIA IR: NVIDIA and Nebius", "https://investor.nvidia.com/news/press-release-details/2026/NVIDIA-and-Nebius-Partner-to-Scale-Full-Stack-AI-Cloud",
    "About 8.3% at $94.94 a share. Nebius plans more than 5 GW of NVIDIA systems by 2030.", loop="L6")
rel("R25", "NBIS", "NVDA", "purchase", None, "2026-03-11", "inferred", "commercial",
    "NVIDIA IR: NVIDIA and Nebius", "https://investor.nvidia.com/news/press-release-details/2026/NVIDIA-and-Nebius-Partner-to-Scale-Full-Stack-AI-Cloud",
    "Nebius buys NVIDIA systems for its AI cloud. Value not disclosed.", loop="L6")
# ---- IREN
rel("R26", "MSFT", "IREN", "purchase", 9.7, "2025-11-03", "filed", "commercial",
    "IREN press release via Seeking Alpha", "https://seekingalpha.com/pr/20289163-iren-secures-9_7bn-ai-cloud-contract-with-microsoft",
    "Five-year GB300 cloud contract with a 20% prepayment.")
rel("R27", "IREN", "DELL", "purchase", 5.8, "2025-11-03", "filed", "commercial",
    "Yahoo Finance: IREN signs Microsoft", "https://finance.yahoo.com/news/iren-signs-microsoft-9-7-132523930.html",
    "GPUs and related equipment for the Microsoft contract, NVIDIA GB300 inside.", loop="L7")
rel("R28", "NVDA", "IREN", "warrant", 2.1, "2026-05-07", "filed", "vendor-financing",
    "NVIDIA IR: NVIDIA and IREN", "https://investor.nvidia.com/news/press-release-details/2026/NVIDIA-and-IREN-Announce-Strategic-Partnership-to-Accelerate-Deployment-of-up-to-5-Gigawatts-of-AI-Infrastructure",
    "Five-year right to buy up to 30 million IREN shares at $70. IREN's fleet runs on NVIDIA GPUs.", loop="L7",
    amt_note="up to")
# ---- Google, Fluidstack and the miners
rel("R29", "GOOGL", "FLUIDSTACK", "backstop", 3.2, "2025-08-18", "filed", "credit-support",
    "Investing.com via Reuters: Google raises TeraWulf backstop", "https://ng.investing.com/news/stock-market-news/terawulf-stock-rises-as-google-increases-backstop-to-32-billion-93CH-2068782",
    "Google backstops Fluidstack's lease obligations at TeraWulf's Lake Mariner campus to support project debt.")
rel("R30", "TERA", "GOOGL", "warrant", None, "2025-08-18", "filed", "credit-support",
    "Crypto Briefing: TeraWulf and Google", "https://cryptobriefing.com/terawulf-google-backing-lake-mariner/",
    "Warrants for about 73.5 million TeraWulf shares, about 14%, paid for with the backstop.", amt_note="~14% of WULF")
rel("R31", "FLUIDSTACK", "WULF", "lease", 3.7, "2025-08-14", "filed", "commercial",
    "The Block: TeraWulf and Fluidstack", "https://www.theblock.co/post/366959/bitcoin-miner-terawulf-shares-jump-50-after-google-secures-8-stake-as-part-of-3-7-billion-10-year-ai-compute-deal",
    "Two 10-year colocation agreements, up to $8.7bn with extensions.")
rel("R32", "GOOGL", "FLUIDSTACK", "backstop", 1.4, "2025-09-25", "filed", "credit-support",
    "Cooley: Fluidstack and Cipher Mining", "https://www.cooley.com/news/coverage/2025/2025-09-25-fluidstack-announces-%243-billion-in-contracted-revenue-for-10-year-hpc-data-center-lease-agreement-with-cipher-mining",
    "Google backstops Fluidstack's lease obligations at Cipher's Barber Lake site.")
rel("R33", "CIPH", "GOOGL", "warrant", None, "2025-09-25", "filed", "credit-support",
    "Decrypt: Cipher, Fluidstack and Google", "https://decrypt.co/341339",
    "Warrants for about 24 million Cipher shares, about 5.4%.", amt_note="~5.4% of CIFR")
rel("R34", "FLUIDSTACK", "CIFR", "lease", 3.0, "2025-09-25", "filed", "commercial",
    "Cooley: Fluidstack and Cipher Mining", "https://www.cooley.com/news/coverage/2025/2025-09-25-fluidstack-announces-%243-billion-in-contracted-revenue-for-10-year-hpc-data-center-lease-agreement-with-cipher-mining",
    "10-year lease, 168 MW, up to $7bn with extensions.")
rel("R35", "AMZN", "CIFR", "lease", 5.5, "2025-11-03", "filed", "commercial",
    "Forklog: Cipher and AWS", "https://forklog.com/en/?p=90599", "15-year lease for 300 MW, rent from August 2026.")
rel("R36", "FLUIDSTACK", "HUT", "lease", 7.0, "2025-12", "reported", "commercial", S1, None,
    "River Bend: 15-year lease to Fluidstack for Anthropic, Google backstop. Capacity under construction.")
rel("R37", "FLUIDSTACK", "WULF", "lease", 19.0, "2026", "reported", "commercial", S1, None,
    "Hawesville: about $19bn over 20 years to Fluidstack for Anthropic. First capacity H2 2027, so the lease has not started.")
# ---- Meta and Blue Owl
rel("R38", "BLUEOWL", "HYPERION", "jv", 27.0, "2025-10-21", "filed", "jv",
    "Meta newsroom: Hyperion joint venture", "https://about.fb.com/news/2025/10/meta-blue-owl-capital-develop-hyperion-data-center/",
    "Blue Owl funds own 80%, Meta 20%. About $27bn of development cost funded pro rata. Blue Owl put in about $7bn of cash and Meta took a one-time $3bn distribution.",
    loop=None)
rel("R39", "META", "HYPERION", "guarantee", 41.5, "2026-09-30", "filed", "credit-support",
    "Meta 10-Q, quarter to 30 Sep 2026", "https://www.sec.gov/Archives/edgar/data/1326801/000162828026066773/meta-20260930.htm",
    "Residual value guarantees to the unconsolidated Louisiana and Texas data center Ventures that lease to Meta. No liability recorded. Covers more than Hyperion.")
# ---- Anthropic
rel("R40", "AMZN", "ANTHROPIC", "equity", 8.0, "2024-11-22", "filed", "vendor-financing",
    "NBC News: Amazon invests another $4bn", "https://www.nbcnews.com/business/business-news/amazon-invest-another-4-billion-anthropic-openais-biggest-rival-rcna181360",
    "Total $8bn by November 2024. AWS became Anthropic's primary cloud and training partner.", loop="L8")
rel("R41", "AMZN", "ANTHROPIC", "equity", 5.0, "2026-04-20", "reported", "vendor-financing", S1, None,
    "Series H strategic tranche at a $355bn post-money value.", loop="L8")
rel("R42", "ANTHROPIC", "AMZN", "purchase", 110.0, "2026-06-30", "reported", "commercial", S1, None,
    "At least $110bn payable regardless of usage, May 2026 to April 2036. Trainium and NVIDIA.", loop="L8")
rel("R43", "GOOGL", "ANTHROPIC", "equity", 10.0, "2026-04-24", "reported", "vendor-financing", S1, None,
    "Series H strategic tranche at $350bn, with up to $30bn more tied to performance. Stake capped at 14.99%.", loop="L9")
rel("R44", "ANTHROPIC", "GOOGL", "purchase", 114.5, "2026-06-30", "reported", "commercial", S1, None,
    "Google Cloud: at least $114.5bn payable regardless of usage, April 2026 to July 2033. Includes the October 2025 TPU expansion.",
    loop="L9")
rel("R45", "ANTHROPIC", "GOOGL", "purchase", None, "2025-10-23", "filed", "commercial",
    "Anthropic: expanding use of Google Cloud TPUs", "https://www.anthropic.com/news/expanding-our-use-of-google-cloud-tpus-and-services",
    "Up to one million TPUs, worth tens of billions of dollars. Folded into the $114.5bn S-1 figure, so not added.",
    status="superseded", loop="L9", overlap="R44")
rel("R46", "MSFT", "ANTHROPIC", "equity", 5.0, "2025-11-18", "announced", "vendor-financing",
    "Anthropic: Microsoft, NVIDIA and Anthropic partnerships", "https://www.anthropic.com/news/microsoft-nvidia-anthropic-announce-strategic-partnerships",
    "Microsoft to invest up to $5bn.", loop="L10", amt_note="up to")
rel("R47", "ANTHROPIC", "MSFT", "purchase", 30.0, "2025-11-18", "filed", "commercial",
    "Anthropic: Microsoft, NVIDIA and Anthropic partnerships", "https://www.anthropic.com/news/microsoft-nvidia-anthropic-announce-strategic-partnerships",
    "$30bn of Azure compute. Raised to at least $44.9bn in the S-1, so not added.", status="superseded", loop="L10",
    overlap="R48")
rel("R48", "ANTHROPIC", "MSFT", "purchase", 44.9, "2026-10", "reported", "commercial", S1, None,
    "At least $44.9bn, November 2026 to May 2033. Undelivered tranches can be cancelled.", loop="L10")
rel("R49", "NVDA", "ANTHROPIC", "equity", 10.0, "2025-11-18", "announced", "vendor-financing",
    "Anthropic: Microsoft, NVIDIA and Anthropic partnerships", "https://www.anthropic.com/news/microsoft-nvidia-anthropic-announce-strategic-partnerships",
    "NVIDIA to invest up to $10bn. Anthropic committed up to 1 GW of Grace Blackwell and Vera Rubin capacity.", loop="L11",
    amt_note="up to")
rel("R50", "ANTHROPIC", "NVDA", "purchase", None, "2025-11-18", "announced", "commercial",
    "Anthropic: Microsoft, NVIDIA and Anthropic partnerships", "https://www.anthropic.com/news/microsoft-nvidia-anthropic-announce-strategic-partnerships",
    "Up to 1 GW of NVIDIA systems, largely through clouds. Value not disclosed.", loop="L11")
rel("R51", "ANTHROPIC", "AVGO", "lease", 161.2, "2026-10", "reported", "commercial", S1, None,
    "About $161.2bn of rent excluding interest: five-year master equipment leases of Google TPUs through two SPV subsidiaries, parent guarantee, cross-default.",
    loop="L12")
rel("R52", "AVGO", "ANTHROPIC", "loan", 42.0, "2026-10-01", "reported", "vendor-financing", S1, None,
    "Convertible promissory note facility authorised 1 Oct 2026 to meet compute lease obligations. Broadcom is landlord and lender to the same tenant.",
    loop="L12", amt_note="authorised, undrawn")
rel("R53", "AVGO", "ANTHROPIC", "backstop", 29.0, "2026-08-02", "inferred", "credit-support",
    "Broadcom 10-Q, quarter to 2 Aug 2026", "https://www.sec.gov/Archives/edgar/data/1730168/000173016826000080/avgo-20260802.htm",
    "Backstop to a financial partner for a customer's five-year AI rack lease obligations, up to $29bn as racks deploy. The 10-Q does not name the customer; KauserOS reads it as Anthropic. It supports the same leases as R51, so it is not added.",
    loop="L12", overlap="R51", amt_note="maximum")
rel("R54", "ANTHROPIC", "SPCX", "purchase", 120.5, "2026-10", "reported", "commercial", S1, None,
    "Up to $120.5bn of GPU compute at about $3.1bn a month from December 2026. Non-cancellable to early 2027, then 90-day exit rights.",
    amt_note="up to")
rel("R55", "ANTHROPIC", "AMD", "purchase", 20.0, "2026-10", "reported", "commercial", S1, None,
    "More than $20bn of Helios racks if full capacity is procured, up to 2 GW of MI450 from 2027.", loop="L13",
    amt_note="more than")
rel("R56", "AMD", "ANTHROPIC", "equity", 5.0, "2026-10", "reported", "vendor-financing", S1, None,
    "AMD to buy up to $5bn of Anthropic stock alongside the Helios sale.", loop="L13", amt_note="up to")
rel("R57", "MU", "ANTHROPIC", "equity", None, "2026-05-28", "reported", "strategic-equity", S1, None,
    "Micron joined Series H with Samsung and SK hynix: an HBM supplier on the cap table of a fast-growing customer. Amount not disclosed.")
# ---- NVIDIA strategic stakes in suppliers and partners
rel("R58", "NVDA", "INTC", "equity", 5.0, "2025-09-18", "filed", "strategic-equity",
    "NVIDIA newsroom: NVIDIA and Intel", "https://nvidianews.nvidia.com/news/nvidia-and-intel-to-develop-ai-infrastructure-and-personal-computing-products",
    "Common stock at $23.28 a share. Intel builds custom x86 CPUs for NVIDIA platforms.")
rel("R59", "NVDA", "NOK", "equity", 1.0, "2025-10-28", "filed", "strategic-equity",
    "NVIDIA IR: NVIDIA and Nokia", "https://investor.nvidia.com/news/press-release-details/2025/NVIDIA-and-Nokia-to-Pioneer-the-AI-Platform-for-6G--Powering-Americas-Return-to-Telecommunications-Leadership/default.aspx",
    "Subscription at $6.01 a share. Nokia builds AI-RAN products on NVIDIA's platform.")
rel("R60", "NVDA", "SNPS", "equity", 2.0, "2025-12-01", "filed", "strategic-equity",
    "NVIDIA newsroom: NVIDIA and Synopsys", "https://nvidianews.nvidia.com/news/nvidia-and-synopsys-announce-strategic-partnership-to-revolutionize-engineering-and-design",
    "Common stock at $414.79 a share, about 2.6% of Synopsys.")
rel("R61", "NVDA", "LITE", "equity", 2.0, "2026-03-02", "filed", "strategic-equity",
    "NVIDIA IR: NVIDIA and Lumentum", "https://investor.nvidia.com/news/press-release-details/2026/NVIDIA-Announces-Strategic-Partnership-With-Lumentum-to-Develop-State-of-the-Art-Optics-Technology/default.aspx",
    "Funds R&D, capacity and a new US fab.")
rel("R62", "NVDA", "LITE", "purchase", None, "2026-03-02", "filed", "commercial",
    "NVIDIA IR: NVIDIA and Lumentum", "https://investor.nvidia.com/news/press-release-details/2026/NVIDIA-Announces-Strategic-Partnership-With-Lumentum-to-Develop-State-of-the-Art-Optics-Technology/default.aspx",
    "Multibillion-dollar purchase commitment and capacity access rights for laser components. Amount not disclosed.")
rel("R63", "NVDA", "COHR", "equity", 2.0, "2026-03-02", "filed", "strategic-equity",
    "The Register: NVIDIA invests $4bn in photonics", "https://www.theregister.com/2026/03/02/nvidia_4b_us_photonics_manufacturing/",
    "Funds R&D and US manufacturing.")
rel("R64", "NVDA", "COHR", "purchase", None, "2026-03-02", "filed", "commercial",
    "The Register: NVIDIA invests $4bn in photonics", "https://www.theregister.com/2026/03/02/nvidia_4b_us_photonics_manufacturing/",
    "Multibillion-dollar purchase commitment for optical networking products. Amount not disclosed.")
rel("R65", "NVDA", "GLW", "warrant", 3.2, "2026-05-06", "filed", "strategic-equity",
    "The Next Web: NVIDIA and Corning warrants", "https://thenextweb.com/news/nvidia-corning-500m-warrant-fiber-optics-partnership",
    "$500m pre-funded warrant for 3 million shares plus a warrant for 15 million shares at $180 (8-K). Funds three US optical plants.",
    amt_note="up to")
rel("R66", "META", "GLW", "purchase", 6.0, "2026", "reported", "commercial",
    "Nasdaq: Corning and NVIDIA", "https://www.nasdaq.com/articles/light-speed-returns-corning-cashes-nvidia-growth",
    "Multi-year fibre supply agreement, as reported. Not checked against a Corning or Meta filing.")
rel("R67", "NVDA", "SHAZ", "guarantee", 4.9, "2026-11", "reported", "credit-support",
    "SALP letter, 28 Nov 2026 (project doc)", None, "Six-year guarantee on 40,000 GPUs. SALP led Sharon AI's equity raise.")

NODES = {  # non-universe parties
    "OPENAI": ("OpenAI", "private", "AI lab"), "ANTHROPIC": ("Anthropic", "private", "AI lab"),
    "FLUIDSTACK": ("Fluidstack", "private", "AI cloud"), "SBENERGY": ("SB Energy", "private", "Developer (SoftBank)"),
    "SOFTBANK": ("SoftBank Group", "listed abroad", "Investor"), "BLUEOWL": ("Blue Owl funds", "listed", "Private credit"),
    "HYPERION": ("Hyperion JV", "SPV", "Data centre JV"),
}
ALIAS = {"TERA": "WULF", "CIPH": "CIFR"}
for r in R:
    r["src"] = ALIAS.get(r["src"], r["src"])
    r["dst"] = ALIAS.get(r["dst"], r["dst"])

LOOPS = {
    "L1": "NVIDIA invests in and guarantees for OpenAI, which buys NVIDIA systems",
    "L2": "AMD gives OpenAI warrants on its own stock; OpenAI buys AMD GPUs",
    "L3": "Microsoft owns about 27% of OpenAI; OpenAI buys Azure",
    "L4": "Amazon invests in OpenAI in the same round as a larger AWS contract",
    "L5": "NVIDIA owns part of CoreWeave, backstops its unsold capacity and sells it GPUs",
    "L6": "NVIDIA owns about 8.3% of Nebius, which buys NVIDIA systems",
    "L7": "NVIDIA holds IREN warrants; IREN buys NVIDIA GPUs through Dell",
    "L8": "Amazon invests in Anthropic; Anthropic commits at least $110bn to AWS",
    "L9": "Google invests in Anthropic; Anthropic commits at least $114.5bn to Google Cloud",
    "L10": "Microsoft invests in Anthropic; Anthropic commits at least $44.9bn to Azure",
    "L11": "NVIDIA invests in Anthropic; Anthropic commits to NVIDIA capacity",
    "L12": "Broadcom leases chips to Anthropic and lends it money to pay the rent",
    "L13": "AMD buys Anthropic stock while selling Anthropic Helios racks",
}

if __name__ == "__main__":
    out = {"asOf": "2026-12-02", "unit": "US$ bn", "records": R, "nodes": NODES, "loops": LOOPS,
           "evidence": {"filed": "In an SEC filing or a definitive agreement announced by a party",
                        "announced": "Announced by a party but non-binding, a term sheet, or terms not final",
                        "reported": "Press reports or KauserOS project notes; not confirmed by a party in a source we read",
                        "inferred": "KauserOS inference; the counterparty is not named in the disclosure"},
           "patterns": {"vendor-financing": "The financier also sells to the counterparty, so some of the money can come back as its revenue",
                        "credit-support": "A guarantee or backstop of someone else's obligation",
                        "strategic-equity": "A stake in a supplier or partner, with no sale back to the investor in the same deal",
                        "commercial": "A customer contract or lease",
                        "jv": "A joint venture or SPV that keeps debt off a sponsor's balance sheet"}}
    path = sys.argv[1] if len(sys.argv) > 1 else "network.json"
    json.dump(out, open(path, "w"), indent=1)
    act = [r for r in R if r["status"] == "active"]
    print(len(R), "records,", len(act), "active,", sum(1 for r in act if r["overlap"]), "overlapping")
