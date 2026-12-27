---
lang: en
title: Nvidia's AI Chips Now Consume 6–9% of Global EUV Lithography Capacity—And 58%
  of It Comes From HBM Memory
description: A December 2026 Epoch AI analysis estimates Nvidia's AI accelerators
  use 6% to 9% of worldwide extreme ultraviolet (EUV) lithography capacity—up from
  ~1% in 2023. Surprisingly, roughly 58% of that EUV footprint now goes to High-Bandwidth
  Memory (HBM) rather than GPU logic dies.
pubDate: '2026-12-28T08:15:00+09:00'
category: Science & Tech
tags:
- Nvidia
- EUVLithography
- HBM
- ASML
- AISemiconductors
translationSlug: nvidia-ai-chips-6-to-9-percent-global-euv-capacity-hbm-shift-2026
heroImage: /images/mon4-gpu-blade-hero.jpg
heroAlt: 'Disassembled display of a glycol-cooled AI GPU server blade showing liquid
  cooling manifolds, compute modules, and memory components (Photo: Steve Jurvetson,
  CC BY 4.0)'
sourceNote: Cross-checked from Epoch AI's December 2026 data insight ('Nvidia's AI
  chips use 6–9% of world EUV capacity, up from 1% in 2023'), ASML technical documentation,
  and South Korean memory-industry reporting on HBM4E.
draft: false
---

If you ask semiconductor engineers to name the single tightest physical chokepoint in modern technology, almost every answer points to one machine: the <strong>extreme ultraviolet (EUV) lithography scanner</strong>, built exclusively by **ASML** in the Netherlands. From smartphone processors to laptop CPUs and cloud servers, virtually every leading-edge chip on Earth competes for exposure time inside a finite global fleet of these scanners.

A December 2026 data analysis by AI research institute **Epoch AI** reveals just how dramatically artificial intelligence has redrawn that manufacturing map. According to Epoch AI's model, <strong>Nvidia's flagship AI chips alone consumed an estimated 6% to 9% (modeled at 5.8%–8.9%) of the world's total EUV lithography capacity in 2026</strong>—a striking leap from roughly **1%** just three years earlier in 2023.

## 1. A 19-Fold Surge in EUV Exposures in Just Three Years

To quantify Nvidia's true physical manufacturing footprint, Epoch AI modeled shipments across accelerator generations alongside the EUV layer requirements of both logic dies (GPUs) and the <strong>High-Bandwidth Memory (HBM)</strong> stacks packaged beside them—measuring demand in EUV exposures (where one exposure equals one full silicon wafer passing through an EUV scanner for a single patterning layer):

| Metric | 2023 | 2026 (Estimated) | Trend & Significance |
| :--- | :--- | :--- | :--- |
| **Nvidia AI Share of Global EUV Capacity** | <strong>~1%</strong> | <strong>6%–9% (5.8%–8.9%)</strong> | Up from 4.1%–6.6% in 2025; projected **6.3%–11.0%** in H1 2027 |
| **Total EUV Exposures for Nvidia AI Chips** | <strong>~0.7 million</strong> | <strong>~13 million</strong> | **Nearly 19× expansion** (unrounded model: 0.73M → 12.6M, ~17×) |
| <strong>EUV Intensity per Chip (Post-Yield-Improvement)</strong> | H100: <strong>~0.31 exposures</strong> | B200 <strong>~1.20</strong> / B300 <strong>~1.51</strong> | Roughly 4×–5× higher EUV workload per accelerator |
| **HBM Share of Nvidia EUV Usage** | <strong>~2%</strong> | <strong>~58% (range 44%–66%)</strong> | **Memory overtook GPU logic as the top EUV consumer** |

The surge is not merely a story of shipping more units—it is a story of <strong>rising per-chip lithography intensity</strong>. While a mature Hopper-generation H100 accelerator required roughly 0.31 wafer-pass-equivalent EUV exposures per chip after yield improvements, Blackwell-era <strong>B200 (~1.20 exposures)</strong> and <strong>B300 (~1.51 exposures)</strong> chips demand four to five times as much EUV machine time per unit.

![Iridescent patterned silicon semiconductor wafer illuminated against a black background](/images/mon4-wafer-black.jpg)
*▲ Each generation of frontier AI silicon packs denser circuitry and larger memory footprints, sharply multiplying the EUV exposures consumed per finished accelerator. (Photo: illustrative silicon wafer, Intel in Deutschland, CC BY-SA 2.0)*

## 2. The Plot Twist: 58% of Nvidia's EUV Footprint Is Memory, Not GPU Logic

Most observers instinctively associate EUV lithography with TSMC printing Nvidia's massive GPU logic dies. Back in 2023, that intuition was mostly right: **HBM accounted for only about 2%** of Nvidia-related EUV utilization because earlier DRAM generations still relied overwhelmingly on deep ultraviolet (DUV) scanners.

By 2026, the balance flipped completely. Epoch AI estimates that <strong>roughly 58% (modeled range 44%–66%) of all EUV exposures attributable to Nvidia's AI chips now come from HBM manufacturing</strong>. Two compounding shifts explain the reversal:

1. <strong>DRAM Makers Embracing EUV</strong>: South Korea's **SK hynix** and <strong>Samsung Electronics</strong> have led the transition of critical ultra-fine layers in advanced HBM DRAM nodes (1b and 1c) to EUV patterning to streamline multi-patterning steps and sustain yields. By contrast, Micron continued relying on DUV multi-patterning through its 1β HBM3E and early HBM4 generations—only beginning EUV adoption at its newer 1-gamma (1c-class) node—highlighting stark process differences across suppliers.
2. <strong>Exploding Memory Capacity per Accelerator</strong>: Modern AI training and inference workloads are acutely memory-bandwidth bound. Packing multiple 8-high and 12-high HBM3E and HBM4 stacks beside each GPU consumes far more silicon wafer area per gigabyte than conventional commodity DRAM—turning memory fabs into the primary driver of EUV demand inside AI hardware.

![Front and back view of an SK hynix DDR5 DRAM memory module](/images/mon4-skhynix-memory.jpg)
*▲ With HBM surging from roughly 2% of Nvidia's EUV usage in 2023 to ~58% in 2026, advanced Korean DRAM and HBM fabs have become the decisive lithography bottleneck for global AI hardware. Pictured: an SK hynix 16GB DDR5 UDIMM DRAM module. (Photo: ITEagle Europe - Sebastiaan Broekhoven, CC BY-SA 4.0)*

## 3. Outpacing ASML's Expansion—And Why Korea's HBM Strategy Matters More Than Ever

ASML has not stood still. Global EUV capacity expanded by roughly **24% to 25%** in 2026 alone, while ASML and industry shipment outlooks point toward 80+ EUV scanners heading into 2027. Yet <strong>Nvidia's EUV demand grew roughly 1.7× in 2026</strong>, outrunning global capacity additions and putting its projected share on track for <strong>6.3% to 11.0% in the first half of 2027</strong>.

![Modern white-faceted facade of ASML headquarters Building 3 in Veldhoven, Netherlands](/images/mon4-asml-hq.jpg)
*▲ ASML in Veldhoven remains the world's sole manufacturer of EUV lithography tools. Even with global EUV capacity growing ~24%–25% annually, frontier AI demand is still absorbing a larger slice of the pie. (Photo: ReynaersAlu1, CC BY-SA 4.0)*

That physics-level constraint puts South Korea's memory ecosystem squarely at the center of global AI economics. When every EUV slot and DRAM wafer start is scarce, maximizing usable HBM cubes per wafer directly shapes how many AI clusters hyperscalers can deploy. In late December 2026, for example, South Korean industry reports highlighted **SK hynix** moving into early mass production of **8-high HBM4E** alongside higher-capacity 12-high stacks—a strategic trade-off that allows up to **50% more HBM cube output** (compared with 12-high stacks) from the same DRAM die budget to meet urgent hyperscaler volume demand.

![ASML air freight containers staged behind a flatbed trailer inside a fenced yard in Tainan, Taiwan](/images/mon4-asml-tainan-freight.jpg)
*▲ ASML air-freight containers photographed in Tainan, Taiwan. The East Asian EUV corridor linking Taiwanese logic foundries and South Korean HBM memory fabs now sets the physical speed limit of global AI compute scaling. (Photo: 4300streetcar, CC BY 4.0)*

Ultimately, Epoch AI's numbers offer a grounded reality check for anyone tracking the AI boom: beneath the software headlines and data-center power projections sits an intensely physical manufacturing bottleneck. With one company's AI accelerators claiming up to 9% of planet Earth's EUV lithography capacity—and more than half of that workload sitting inside HBM memory stacks—future AI supply will be decided as much inside Korean DRAM cleanrooms as inside Silicon Valley chip-design labs.

## Primary Sources & References

- [Epoch AI — Nvidia's AI chips use 6–9% of world EUV capacity, up from 1% in 2023](https://epoch.ai/data-insights/nvidia-euv-capacity-share) (by Luukas Heydemann, December 22, 2026 — global EUV share, 0.7M to 13M exposures, ~58% HBM share, and H100/B200/B300 intensity estimates)
- [ASML — EUV Lithography Systems](https://www.asml.com/en/products/euv-lithography-systems) — Official product and technology overview of extreme ultraviolet lithography systems
- [SK hynix Newsroom — Mass Production of HBM4E](https://news.skhynix.com/en/mass-production-hbm4e/) (December 27, 2026 — official release covering 1c DRAM-based HBM4E production)

*(Disclaimer: This article is an objective semiconductor-industry and technology analysis based on public research by Epoch AI and industry documentation. It does not constitute investment advice regarding Nvidia, ASML, TSMC, SK hynix, Samsung Electronics, or any other company.)*