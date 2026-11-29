"""Write data/studies.json — the research register.

Each entry is a study the programme could run, stated at the level of a research question,
the gap it closes, the readouts that would answer it, and the approvals it needs. Bench
procedure is deliberately not specified here: protocols belong in the approved IACUC/IRB
documents, not in a book's data file.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STUDIES = [
    dict(id="ST01", phase=0, title="Solute permeability of wood frog cells to glucose and urea",
         question="How fast do glucose and urea cross wood frog cell membranes, and how does that change with temperature?",
         gap=["V29"],
         why="The two-parameter transport model cannot run for the frog's own cryoprotectants without Ps. No value has been published for any wood frog cell.",
         approach="Volume-transient measurements on isolated cells under step changes of each solute at several temperatures, fitted with the lab's two-parameter model.",
         readouts=["Cell volume against time", "Lp, Ps and their activation energies with confidence intervals", "Osmotically inactive volume"],
         comparator="A freeze-intolerant ranid (Rana pipiens) run in parallel",
         approvals=["IACUC protocol", "State scientific collection or import permits", "Amphibian disease biosecurity"],
         cost="$", duration="3-4 months", widget="cell", refs=["P63", "P64", "P66"], partners=["L22", "L03"]),
    dict(id="ST02", phase=1, title="Water permeability of frog kidney, heart and brain tissue",
         question="What are Lpg and E_Lp for the organs the programme plans to work on, and are they as steep as liver's?",
         gap=["V30"],
         why="The founders plan to work on kidney, heart or brain, but liver is the only frog tissue with measured transport parameters.",
         approach="Repeat the published liver method (calorimetry across cooling rates plus cryomicroscopy) organ by organ, with stereology for each organ's geometry.",
         readouts=["Heat-release curves by cooling rate", "Lpg, E_Lp and Vb per organ", "Vascular spacing and cell size"],
         comparator="Liver run alongside as an internal standard against V01-V03",
         approvals=["IACUC protocol", "State permits"],
         cost="$$", duration="6 months", widget="cell", refs=["P63", "P67"], partners=["L22", "L16"]),
    dict(id="ST03", phase=1, title="Single-tissue baseline replication, kidney first",
         question="Can published freeze-thaw biochemistry be reproduced in one isolated wood frog tissue with tight enough variance to build on?",
         gap=["Gate A"],
         why="Liver's regenerative capacity masks injury; kidney tests osmotic shrinkage and urea handling directly. Replication before extension is the whole point of Gate A.",
         approach="Matched freeze-thaw arms at baseline and elevated cryoprotectant, against unfrozen controls, sampled before freezing, while frozen, on early thaw and after recovery.",
         readouts=["Glucose, urea, lactate and alanine", "Membrane integrity and ATP", "Wet mass change (edema)", "fr10, li16, fr47 and antioxidant transcripts"],
         comparator="Unfrozen slices and a freeze-intolerant species",
         approvals=["IACUC protocol", "State permits"],
         cost="$$", duration="4-6 months", widget="frog", refs=["P23", "P52", "P55", "P59"], partners=["L02", "L07"]),
    dict(id="ST04", phase=1, title="What restarts the heart",
         question="Which event triggers the first heartbeat after thaw: rewarming of pacemaker tissue, restored ion gradients, ATP recovery, or a circulating signal?",
         gap=["C23"],
         why="Cardiac function is the first to return on thaw, but the trigger is unidentified. This is the founders' own opening question, from the first night at Hacker Dojo.",
         approach="Electrocardiography through freeze and thaw in intact animals, then isolated perfused hearts thawed with single pathways blocked one at a time.",
         readouts=["Time to first beat", "Beat-rate recovery curve", "Energy charge in pacemaker tissue at first beat", "Effect of each blocked pathway"],
         comparator="Hearts cooled without freezing, and a freeze-intolerant species",
         approvals=["IACUC protocol"],
         cost="$$", duration="6 months", widget="frog", refs=["P08", "P17"], partners=["L06", "L13"]),
    dict(id="ST05", phase=1, title="Brain tissue, frog and human, on separate benches",
         question="Which injury markers separate freeze-tolerant frog brain from mammalian brain after an identical freeze-thaw?",
         gap=["V30", "Translational weight of the brain epigenetics findings"],
         why="Brain is the founders' strongest scientific interest, and the team already holds human ALS brain samples with protocols in hand.",
         approach="Frog brain slices through the ST03 design with histone modification panels. Human post-mortem tissue only under a formal IRB determination and executed material transfer agreement, on a physically segregated bench with its own specimen prefix.",
         readouts=["Viability staining", "Excitotoxicity markers", "Histone modifications", "Edema"],
         comparator="Unfrozen slices and mouse brain slices",
         approvals=["IACUC protocol", "Formal IRB determination (never self-exempt)", "MTA/DUA confirming donor consent covers translational use", "HIPAA decedent safeguards", "BSL-2 practice"],
         cost="$$", duration="6-9 months", widget=None, refs=["P51"], partners=["SF10", "SF11"]),
    dict(id="ST06", phase=1, title="Frog proteins in mammalian cells",
         question="Do Fr10 and Li16 protect mammalian cells as they protected insect cells, and how do they compare with synthetic ice-recrystallisation inhibitors?",
         gap=["Gate B"],
         why="Biggar 2013 showed protection in silkworm cells. No mammalian test appears anywhere in the corpus, and the whole translational thesis rests on one.",
         approach="Express each protein in mammalian cell lines under institutional biosafety registration; test recombinant Fr10 as an additive; run head-to-head against a synthetic inhibitor and against the frog's own glucose-urea pair.",
         readouts=["Post-thaw survival and recovery", "Ice recrystallisation by splat assay", "Membrane integrity", "Dose-response per additive"],
         comparator="Empty-vector cells, cryoprotectant alone, and a synthetic inhibitor",
         approvals=["IBC registration under the NIH Guidelines", "BSL-1 or BSL-2 as the vector requires"],
         cost="$$", duration="9-12 months", widget="cocktail", refs=["P16", "P32"], partners=["L02", "L10", "L12"]),
    dict(id="ST07", phase=2, title="Inbred mouse organ preservation with frog-inspired protocols",
         question="Does a frog-inspired protocol preserve a mouse kidney or heart better than static cold storage on pre-registered endpoints?",
         gap=["Gate C"],
         why="Genetically identical animals are what make modest effects detectable and the result reproducible. This is the study the founders named on the first night.",
         approach="Pre-registered comparison of the best Gate B protocol against static cold storage and against a published partial-freezing or supercooling protocol, in inbred mice, with analysis plan and endpoints fixed before the first animal.",
         readouts=["Graft function on reperfusion", "Edema", "Energy charge", "Histology", "Survival where transplant is performed"],
         comparator="Static cold storage at the same duration, and a published subzero protocol",
         approvals=["IACUC protocol covering strain, housing and euthanasia", "IBC registration for any recombinant material", "Veterinary oversight"],
         cost="$$$", duration="12-18 months", widget="benchmark", refs=["P43", "P53", "P37"], partners=["L19", "L20", "SF06"]),
    dict(id="ST08", phase=0, title="Calibrate and publish the virtual lab",
         question="How far can a model calibrated only to published wood frog data predict measurements it never saw?",
         gap=["Model credibility"],
         why="A simulator that has not been tested out of sample is a drawing, not an instrument. The repeated freeze-thaw amplification (P25) and the erythrocyte data (P64) are natural held-out sets.",
         approach="Fit to the 1986 glucose time course alone, then predict the freeze-thaw cycling result and the red-cell cryoprotectant dose-response without refitting; publish code, data and the failures.",
         readouts=["Held-out prediction error", "Parameter sensitivity", "A written list of where the model fails"],
         comparator="The model's own fitted-only predictions",
         approvals=[],
         cost="$", duration="2-3 months", widget="frog", refs=["P25", "P64", "P63"], partners=["L17"]),
    dict(id="ST09", phase=0, title="Citizen-science phenology and a northern range check",
         question="Where and when are wood frogs now breeding and overwintering at the northern edge of the range, and how many autumn freeze-thaw cycles do they actually get?",
         gap=["Field data at the range edge since the 2014-2016 work"],
         why="Cryoprotectant loading depends on autumn freeze-thaw cycles. That is a field measurement, and it scales only with volunteers.",
         approach="Standardised acoustic monitoring and hibernaculum temperature logging at volunteer-run sites, aligned with existing programmes rather than competing with them; analysis with the published call-detection method.",
         readouts=["First-call dates by site and year", "Soil temperature traces and cycle counts", "Occurrence records at the range edge"],
         comparator="The 2014-2016 Alaska baselines",
         approvals=["Permits where animals are handled (observation and recording generally need none)", "Data-sharing agreement with partner programmes"],
         cost="$", duration="Seasonal, ongoing", widget=None, refs=["P41", "P19", "P58"], partners=["CS01", "CS04", "L33"]),
    dict(id="ST10", phase=3, title="Frozen frog tissue on a spaceflight payload",
         question="Does freeze-tolerant tissue survive the combination of microgravity and deep-space-like radiation better than freeze-intolerant tissue?",
         gap=["S14"],
         why="No study in the corpus has flown wood frogs or their tissue. The comparison has never been made, which makes it a genuine first rather than a replication.",
         approach="Frozen or vitrified frog tissue and cells, paired with mammalian controls, as a passive payload on an existing platform; ground controls under matched thermal and radiation exposure; data deposited in the open spaceflight repository.",
         readouts=["Post-flight viability and membrane integrity", "DNA damage markers", "Oxidative damage markers", "Transcriptomes against ground controls"],
         comparator="Matched ground controls and freeze-intolerant tissue",
         approvals=["IACUC for tissue collection", "Payload safety review", "Export and biosafety review for flight hardware"],
         cost="$$$", duration="18-24 months", widget=None, refs=["S06", "S07", "S11", "S12"], partners=["L29", "L28"]),
    dict(id="ST11", phase=0, title="Reanalyse the public wood frog sequence data",
         question="Do the published freeze, anoxia and dehydration transcriptomes agree with each other once they are processed the same way?",
         gap=["C54", "C56"],
         why="NCBI holds 818 wood frog SRA runs across 17 BioProjects, and most molecular findings come from one laboratory. Reprocessing them uniformly is the cheapest independent replication available, and it needs no animals.",
         approach="Triage every BioProject by tissue, stress, platform and depth; reprocess the eligible runs through one pipeline against the chromosome-level assembly with lifted-over annotation; compare with the published conclusions and with the 2026 liver time course.",
         readouts=["A curated table of usable experiments", "Uniformly processed expression matrices, deposited", "Concordance with each original paper's conclusions"],
         comparator="The original papers' own reported gene lists",
         approvals=["None (public data)"],
         cost="$", duration="2-3 months", widget=None, refs=["P74", "P80", "P56"], partners=["L07"]),
    dict(id="ST12", phase=0, title="Disorder and structure triage of Fr10, Li16 and Fr47",
         question="Are the frog-specific freeze proteins intrinsically disordered, and does that change how they should be engineered?",
         gap=["C52"],
         why="AlphaFold models for Fr10 and Fr47 are low-confidence (pLDDT about 50). A protein-engineering plan that assumes a rigid, dockable fold would rest on a guess.",
         approach="Disorder predictors and alternative structure methods on all three proteins and their homologues in Rana kukunoris and Xenopus, followed by a small circular-dichroism or NMR check on recombinant Fr10 if the predictions disagree.",
         readouts=["Per-residue disorder profiles", "Consensus structural models with confidence", "A go or no-go on structure-guided design"],
         comparator="Known ice-binding proteins and the Xenopus homologue drp10",
         approvals=["None for the computational part; institutional biosafety for recombinant expression"],
         cost="$", duration="1-2 months", widget=None, refs=["P32", "P16"], partners=[]),
]

GATES = [
    "Gate A, after ST01-ST03: single-tissue baselines reproduce published values with tight variance before any mouse work begins.",
    "Gate B, after ST06: a frog protein or frog-inspired cocktail beats its matched control in mammalian cells in at least two independent runs.",
    "Gate C, after ST07: preserved mouse organs beat static cold storage on endpoints registered before the first animal, or the translational thesis is wrong and the programme says so.",
]

meta = {
    "updated": "2026-11-28",
    "note": ("The research programme. Each study is stated as a question, the gap it closes and the readouts "
             "that would answer it. Procedure is intentionally absent: the protocol of record is the approved "
             "IACUC or IRB document, not this file. Phase 0 = in silico or field, 1 = frog tissue and cells, "
             "2 = inbred mice, 3 = human tissue or spaceflight. Cost: $ under 25k, $$ 25k-250k, $$$ over 250k."),
    "gates": GATES,
    "standing_rules": [
        "No study starts before its approvals are in hand, and human, mouse and amphibian streams never share a bench, a cryorack or a specimen prefix.",
        "Endpoints and analysis plans are registered before data collection for any comparison the programme intends to publish.",
        "Negative results are published. A gate that fails is a finding, not a setback to be re-run until it passes.",
    ],
}

if __name__ == "__main__":
    path = os.path.join(ROOT, "data", "studies.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "items": STUDIES}, f, ensure_ascii=False, indent=1)
    print(f"studies.json: {len(STUDIES)} studies")
