"""Write data/claims.json — the evidence ledger.

Every substantive scientific claim the book makes, graded by how well the corpus actually
supports it. This is the file that answers "what is conclusive and where are the gaps".

Grades
  established   Multiple independent measurements, or one definitive study with no contradiction
                in the corpus. Safe to state plainly.
  supported     One good study, or several consistent but partial ones. State with its source.
  contested     Sources disagree, or the literature debates it. State both sides.
  unverified    Appears in the founders' earlier materials or in secondary sources, but no primary
                source was confirmed. Must not be stated as fact.
  open          Nobody knows. These are the research questions.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

C = [
    # ---------------------------------------------------------------- ecology and limits
    dict(id="C01", domain="Ecology and limits", grade="established",
         claim="Wild wood frogs in Interior Alaska stay frozen for about 193 days and survive.",
         detail="193 ± 11 consecutive days (range 175-218) with 100% survival of the tracked animals (n = 18); October-May mean body temperature -6.3 °C.",
         refs=["P19"], chapter=1,
         caution="193 is a mean, not a record. Earlier materials stated it as a maximum."),
    dict(id="C02", domain="Ecology and limits", grade="established",
         claim="Subarctic wood frogs tolerate freezing roughly 10-13 °C below the limits of temperate ones.",
         detail="Alaska animals survived laboratory freezing to -16 °C; temperate populations are lethally injured between -3 and -6 °C.",
         refs=["P18", "P22"], chapter=1,
         caution="The -18.1 °C figure is a field minimum from P19, not a laboratory survival limit. Do not attribute it to P18."),
    dict(id="C03", domain="Ecology and limits", grade="established",
         claim="The wood frog is the only North American amphibian found north of the Arctic Circle.",
         detail="Range runs from the southern Appalachians to the Alaskan tundra.",
         refs=["P19", "P22"], chapter=1, caution=""),
    dict(id="C04", domain="Ecology and limits", grade="contested",
         claim="The wood frog is the most extreme freeze-tolerant vertebrate.",
         detail="It is the best-studied one. The Siberian salamander survives 45 days at -35 °C and brief exposure to -50/-55 °C, which is colder than anything recorded for the wood frog.",
         refs=["P40"], chapter=11,
         caution="Frame the wood frog as the best-studied freeze-tolerant vertebrate, not the most extreme. Earlier materials overstated this."),
    dict(id="C05", domain="Ecology and limits", grade="supported",
         claim="Laboratory freezing for more than about two months is often fatal, even though wild frogs manage seven.",
         detail="Reported in secondary coverage of the field work; the wild animals experience repeated freeze-thaw and natural hibernacula that laboratory protocols do not reproduce.",
         refs=["P19"], chapter=3,
         caution="Secondary source. The gap between laboratory and field survival is itself an open research question."),

    # ---------------------------------------------------------------- physics of freezing
    dict(id="C06", domain="Physics of freezing", grade="established",
         claim="Up to 65-70% of the frog's total body water becomes extracellular ice.",
         detail="Consistent across the Storey reviews and the mitochondria paper.",
         refs=["P38", "P26"], chapter=4, caution=""),
    dict(id="C07", domain="Physics of freezing", grade="supported",
         claim="Extracellular ice often takes 15-20 hours to reach its maximum.",
         detail="Stated in the 2021 Storey review.",
         refs=["P38"], chapter=4,
         caution="The more precise kinetics in earlier materials (maximum at 24 h, half-time 6.5 h, 2%/h) were not confirmed against Rubinsky 1994 and should not be printed as data."),
    dict(id="C08", domain="Physics of freezing", grade="established",
         claim="Survival depends on ice staying outside cells; intracellular ice is lethal.",
         detail="The organising principle of vertebrate freeze tolerance, stated across the reviews and the basis of every transport model in the field.",
         refs=["P26", "P66"], chapter=4, caution=""),
    dict(id="C09", domain="Physics of freezing", grade="established",
         claim="Wood frog blood carries ice-nucleating activity.",
         detail="Nucleating activity measured in plasma; nucleation at high subzero temperatures keeps ice growth slow and extracellular.",
         refs=["P05"], chapter=4,
         caution="The 1990 paper was not re-opened during corpus building; the finding is widely cited."),
    dict(id="C10", domain="Physics of freezing", grade="established",
         claim="Water leaves liver cells fast enough to keep up with ice growth at 2 °C/min but not at 5 °C/min.",
         detail="Fitted parameters for frozen wood frog liver: Lpg 1.76 µm/min/atm, E_Lp 75.5 kcal/mol, osmotically inactive volume 0.4.",
         refs=["P63"], chapter=15,
         caution="Liver only. Nothing equivalent exists for kidney, heart or brain (gap V30)."),
    dict(id="C11", domain="Physics of freezing", grade="established",
         claim="Frozen frogs show no heartbeat, no breathing, no circulation and no detectable brain activity.",
         detail="Clinical arrest is complete; the eye lenses go opaque.",
         refs=["P26"], chapter=4, caution=""),

    # ---------------------------------------------------------------- cryoprotectants
    dict(id="C12", domain="Cryoprotectants", grade="established",
         claim="Freezing triggers massive glucose release from liver glycogen, reaching hundreds of millimolar.",
         detail="Peak blood glucose 257 µmol/mL with liver 188, heart 140, kidney 74 and leg muscle 28 µmol/g in one study; 185 µmol/mL blood with liver 388 in another.",
         refs=["P59", "P60"], chapter=5, caution=""),
    dict(id="C13", domain="Cryoprotectants", grade="established",
         claim="Liver glucose output is fastest in the first hours of freezing, with a half-time of about 5 hours.",
         detail="About 20 µmol/g/h over the first 7 hours.",
         refs=["P59"], chapter=5,
         caution="This is the main time-course constraint on the whole-frog model."),
    dict(id="C14", domain="Cryoprotectants", grade="unverified",
         claim="Plasma glucose rises 40- to 60-fold and heart rate doubles within five minutes of nucleation.",
         detail="Absolute peak concentrations are established (C12). The fold-change, the five-minute onset, the propranolol block and the heart-rate doubling were not confirmed against primary sources.",
         refs=[], chapter=5,
         caution="Do not print. Quote absolute concentrations instead. Earlier materials state all four as fact."),
    dict(id="C15", domain="Cryoprotectants", grade="established",
         claim="Urea is a second cryoprotectant, accumulated before winter rather than at freezing.",
         detail="Reaching roughly 90-100 mM in temperate frogs under dry conditions, and 85-187 µmol/mL in Alaska animals depending on moisture.",
         refs=["P11", "P12", "P22"], chapter=6, caution=""),
    dict(id="C16", domain="Cryoprotectants", grade="established",
         claim="Loading frogs with urea improves their freezing survival.",
         detail="70 µmol/mL urea gave 100% survival of freezing at -4 °C against 64% for saline controls.",
         refs=["P12"], chapter=6,
         caution="One of the few causal, dose-controlled results in the whole corpus."),
    dict(id="C17", domain="Cryoprotectants", grade="established",
         claim="Organs lose a large fraction of their water to extracellular ice, concentrating cryoprotectant in what remains.",
         detail="Muscle loses up to half its water and liver up to two-thirds; cryoprotectant in the remaining fluid reaches 0.2 M in muscle and 2.1 M in liver.",
         refs=["P22"], chapter=9, caution=""),
    dict(id="C18", domain="Cryoprotectants", grade="supported",
         claim="Repeated autumn freeze-thaw cycles raise cryoprotectant levels above what a single freeze achieves.",
         detail="Glucose accumulates with each re-initiation of freezing, with the largest gains reported in muscle and heart and the smallest in liver.",
         refs=["P25"], chapter=3,
         caution="The exact fold values come from a meeting abstract. This is the model's main out-of-sample test and the model currently gets the direction right but the magnitude wrong."),
    dict(id="C19", domain="Cryoprotectants", grade="supported",
         claim="Winter-conditioned Alaska frogs carry an unidentified plasma solute of about 75 mOsm/kg.",
         detail="Measured but not chemically identified in two studies.",
         refs=["P22", "P18"], chapter=6,
         caution="A loose end worth pulling: an unidentified osmolyte in the best-studied freeze-tolerant vertebrate."),
    dict(id="C20", domain="Cryoprotectants", grade="established",
         claim="Wood frogs carry an antifreeze glycolipid in muscle and organs.",
         detail="Identified in frozen wild Alaska animals.",
         refs=["P19"], chapter=8, caution=""),
    dict(id="C21", domain="Cryoprotectants", grade="unverified",
         claim="Urea inhibits GLUT-2 after thawing, keeping northern frogs hyperglycaemic for at least five days.",
         detail="No primary source was located for this mechanism or duration.",
         refs=[], chapter=6, caution="Do not print."),
    dict(id="C22", domain="Cryoprotectants", grade="supported",
         claim="Wood frog liver membranes carry more glucose transporter sites than a freeze-intolerant frog's.",
         detail="Reported as 4.7-fold in the founders' bibliography, citing the 1993 transport study.",
         refs=["P06"], chapter=5,
         caution="The paper was not re-opened; confirm the 4.7-fold figure before printing it."),

    # ---------------------------------------------------------------- thaw and recovery
    dict(id="C23", domain="Thaw and recovery", grade="open",
         claim="What restarts the heart after months of frozen arrest.",
         detail="Cardiac function is the first to return on thaw, but no source in the corpus identifies the trigger. The founders' own first question.",
         refs=["P08"], chapter=10,
         caution="Open question, study ST04. Earlier materials offered a biochemical starter and an electric field as speculation; both remain speculation."),
    dict(id="C24", domain="Thaw and recovery", grade="unverified",
         claim="The heart resumes in 1-2 hours, motor coordination in 8-24 hours, and glycogen over several days.",
         detail="The order is supported; the specific intervals were not confirmed.",
         refs=["P08"], chapter=10,
         caution="Keep the sequence, drop the numbers."),
    dict(id="C25", domain="Thaw and recovery", grade="established",
         claim="Wood frogs raise antioxidant and chaperone defences in anticipation of reoxygenation, not in response to it.",
         detail="Antioxidant enzymes and heat-shock proteins across the freeze-thaw cycle; the 'preparation for oxidative stress' framework.",
         refs=["P31", "P33", "P38"], chapter=10, caution=""),
    dict(id="C26", domain="Thaw and recovery", grade="established",
         claim="Glucose itself improves the frog's antioxidant chemistry.",
         detail="300 mM glucose halves the Km of glutathione reductase for oxidised glutathione, so the same cryoprotectant that controls ice also helps regenerate glutathione.",
         refs=["P28"], chapter=10,
         caution="One of the most elegant results in the corpus: one molecule doing two jobs."),

    # ---------------------------------------------------------------- metabolism
    dict(id="C27", domain="Metabolism", grade="established",
         claim="Frozen frogs run on anaerobic glycolysis and accumulate both lactate and alanine.",
         detail="Alanine from transamination buffers the acidosis a closed system would otherwise accumulate.",
         refs=["P26", "P40"], chapter=7, caution=""),
    dict(id="C28", domain="Metabolism", grade="supported",
         claim="Metabolic rate falls steeply during freezing.",
         detail="Measured in real time through freezing and thawing.",
         refs=["P17"], chapter=7,
         caution="The '>95% suppression' figure in earlier materials was not confirmed against the paper."),
    dict(id="C29", domain="Metabolism", grade="established",
         claim="Key metabolic enzymes are retuned by post-translational modification rather than by making new protein.",
         detail="Liver glutamate dehydrogenase from frozen frogs shows +39% catabolic activity, roughly 60% lower Km for glutamate and NAD+, reduced GTP inhibition, less acetylation and ADP-ribosylation and more lysine methylation.",
         refs=["P27", "P36"], chapter=6, caution=""),
    dict(id="C30", domain="Metabolism", grade="supported",
         claim="Hundreds of liver proteins change abundance across freezing, dehydration and anoxia, and the three stresses overlap only partly.",
         detail="87, 118 and 86 proteins up in dehydrated, anoxic and frozen animals respectively.",
         refs=["P50"], chapter=8, caution=""),

    # ---------------------------------------------------------------- genes and epigenetics
    dict(id="C31", domain="Genes and epigenetics", grade="established",
         claim="Three freeze-responsive genes with no known homologues outside frogs are induced by freezing: fr10, li16 and fr47.",
         detail="li16 encodes a 115-amino-acid protein, with transcript up 3.7-fold and protein 2.4-fold after 24 hours frozen; fr47 rises in heart, lung, liver, muscle, kidney and testes, and also with anoxia and dehydration.",
         refs=["P09", "P10", "P23", "P24"], chapter=8,
         caution="Earlier materials called Li16 a 16 kDa protein and Fr47 a 'ubiquitous sympathetic-profile protein'; neither description comes from the sources."),
    dict(id="C32", domain="Genes and epigenetics", grade="established",
         claim="Fr10 inhibits ice recrystallisation.",
         detail="30 µM Fr10 cut mean ice-crystal grain size by 40% in a splat assay; the protein is secreted and melts at 50.8 °C.",
         refs=["P32"], chapter=8,
         caution="This result is from the 2019 thermal-biology paper, not from the 2013 insect-cell study. Earlier materials attributed it to the wrong paper."),
    dict(id="C33", domain="Genes and epigenetics", grade="supported",
         claim="Expressing Fr10 or Li16 in insect cells improves their survival of freezing.",
         detail="Reported as 1.7-fold for Fr10 and 1.8-fold for Li16 at -6 °C in silkworm BmN cells.",
         refs=["P16"], chapter=8,
         caution="The fold figures were not re-checked. No mammalian equivalent exists anywhere in the corpus; that is study ST06 and the hinge of the whole translational thesis."),
    dict(id="C34", domain="Genes and epigenetics", grade="established",
         claim="Reversible histone modifications track the freeze-thaw cycle in kidney and brain.",
         detail="Methylation, demethylation and acetylation changes in kidney; four histone modifications and three histone proteins responsive in brain.",
         refs=["P51", "P52", "P55"], chapter=8, caution=""),
    dict(id="C35", domain="Genes and epigenetics", grade="established",
         claim="A wood frog reference genome exists but is not annotated.",
         detail="Assembly GCA_028564925.1 (aRanSyl1.merge); researchers lift annotation over from the common frog, Rana temporaria.",
         refs=["P56"], chapter=8,
         caution="An unannotated genome in the best-studied freeze-tolerant vertebrate is itself a gap worth naming."),

    # ---------------------------------------------------------------- translation
    dict(id="C36", domain="Translation", grade="established",
         claim="Rat livers can be stored for days below freezing and still support life after transplant.",
         detail="Supercooled at -6 °C with 3-OMG and PEG: all three-day recipients survived, and about 58% survived with four-day livers.",
         refs=["P21"], chapter=12, caution=""),
    dict(id="C37", domain="Translation", grade="established",
         claim="Human livers have been supercooled, but assessed by perfusion rather than transplant.",
         detail="Five discarded human livers held at -4 °C; ex vivo life extended by 27 hours.",
         refs=["P35"], chapter=12,
         caution="No human organ has been transplanted after subzero preservation. This is the single most important boundary in the field."),
    dict(id="C38", domain="Translation", grade="established",
         claim="Partial freezing has reached ten days in rat livers, judged by simulated transplant.",
         detail="At -15 °C with raised PEG and albumin; ten-day livers were tested by a two-hour simulated transplant (n = 3), not a real one. The 51.4% to 10.3% edema improvement refers to five-day livers.",
         refs=["P43", "P53"], chapter=12,
         caution="Earlier materials presented the ten-day result and the five-day edema numbers together as one finding."),
    dict(id="C39", domain="Translation", grade="established",
         claim="A vitrified organ has been stored for 100 days and transplanted with life-sustaining function.",
         detail="Rat kidneys vitrified, nanowarmed and transplanted; cryoprotectant toxicity was the limiting step.",
         refs=["P44"], chapter=12,
         caution="The strongest result in the field, and the furthest from the wood frog's own strategy."),
    dict(id="C40", domain="Translation", grade="established",
         claim="Isochoric preservation holds large organs below freezing without cryoprotectants or perfusion.",
         detail="Pig liver kept supercooled for 48 hours in a constant-volume chamber; engineered human cardiac microtissue revived after 1-3 days.",
         refs=["P45", "P46", "P39"], chapter=12, caution=""),
    dict(id="C41", domain="Translation", grade="supported",
         claim="Drugs can induce a reversible hypometabolic state useful for preservation.",
         detail="SNC80 slowed metabolism reversibly in Xenopus; a PI3K-mTOR inhibitor with a mitochondria-targeted hydrogen sulfide donor reduced injury in a rat liver transplant model.",
         refs=["P62", "P61"], chapter=13,
         caution="The second result is a preprint. This is the pharmacological route, and it competes with the frog's thermal route rather than depending on it."),
    dict(id="C42", domain="Translation", grade="unverified",
         claim="Human hearts last 4-6 hours and livers under 12 hours in static cold storage.",
         detail="Clinical practice figures from the founders' materials; widely repeated but not sourced in the corpus.",
         refs=[], chapter=12,
         caution="Cite a transplant society or registry source before printing. Everything in the pitch rests on this number."),
    dict(id="C43", domain="Translation", grade="open",
         claim="Whether any wood frog mechanism improves mammalian organ preservation.",
         detail="The founding premise of the venture. No mammalian test of a wood frog protein appears in the corpus, and the successful subzero protocols so far use synthetic agents and machine perfusion rather than frog biology.",
         refs=["P42"], chapter=12,
         caution="Open question, studies ST06 and ST07. The book should say plainly that this is a bet, not a finding."),

    # ---------------------------------------------------------------- space
    dict(id="C44", domain="Space", grade="established",
         claim="Agency concepts for human deep-space stasis use torpor, not freezing.",
         detail="The NASA-funded habitat study explicitly avoids cryogenic freezing; the ESA study estimates a hibernating crew could cut spacecraft mass by about a third.",
         refs=["S01", "S02"], chapter=14, caution=""),
    dict(id="C45", domain="Space", grade="supported",
         claim="Induced torpor has protective effects against radiation damage.",
         detail="Synthetic torpor protected rat liver and testes from photon radiation, with protective effects after heavy-ion exposure; the comparison dates back to irradiated hibernating ground squirrels in 1969.",
         refs=["S03", "S05"], chapter=14, caution=""),
    dict(id="C46", domain="Space", grade="established",
         claim="Subzero preservation is already being developed for spaceflight logistics.",
         detail="Liver tissue grown on the space station, with isochoric supercooling being developed to bring it back; cryopreserved heart cells have been flown, thawed and cultured.",
         refs=["S06", "S07"], chapter=14, caution=""),
    dict(id="C47", domain="Space", grade="open",
         claim="How freeze-tolerant tissue behaves in microgravity and deep-space radiation.",
         detail="No study found has flown wood frogs or tested their freeze tolerance in either condition. Amphibians have flown; this species has not.",
         refs=["S10", "S14"], chapter=14,
         caution="Open question, study ST10. The honest claim is that this is unexplored, not that the frog is the route to human interstellar travel."),

    # ---------------------------------------------------------------- funding and field
    dict(id="C48", domain="Funding and field", grade="supported",
         claim="No active US federal award funds basic wood frog freeze-tolerance biology.",
         detail="A search of the NSF award API for freeze-tolerance awards expiring after 28 November 2026 returned nothing on the species; the one active award involving wood frogs studies disease ecology, not freezing. Federal money in this area funds organ preservation engineering.",
         refs=["F07", "F22"], chapter=16,
         caution="Absence of evidence from two databases, searched on one date. Re-run before making the claim in print."),
    dict(id="C49", domain="Funding and field", grade="established",
         claim="The founding generation of wood frog biochemistry has largely left the field.",
         detail="Kenneth Storey, who published the defining work, died on 5 July 2025; the leader of the Alaska field programme retired in 2024.",
         refs=["L01", "L04"], chapter=16,
         caution="This is why the corpus exists, and the argument for building it now."),
    dict(id="C50", domain="Funding and field", grade="established",
         claim="Volunteer networks already collect wood frog data at a scale no single lab could match.",
         detail="Established programmes run calling surveys, egg-mass counts and acoustic monitoring across the US range.",
         refs=["CS01", "CS03", "CS06"], chapter=17, caution=""),
]


# ---------------------------------------------------------------------------- amendments
# Independent verification, 28 November 2026. Sources: an independent research pass against
# primary literature (report "Primary-Source Verification of Wood Frog Claim Grades"), live
# queries to NCBI Datasets, the NSF Award API, NIH RePORTER, GBIF and iNaturalist, and the
# Claude Science session of 29 Nov 2026 (UTC) that retrieved UniProt, NCBI and AlphaFold records.
# Each amendment records what the claim said before, so a grade can never change silently.
AUDIT = "2026-11-28 independent verification"

AMEND = {
    "C03": dict(grade="supported",
        claim="The wood frog is the only North American frog found north of the Arctic Circle.",
        detail="Range runs from the southern Appalachians to the Alaskan tundra and, in Costanzo et al. 2015, 'to within the Arctic Circle'.",
        caution="Earlier wording said 'amphibian'. No primary survey of all North American amphibians was found; the defensible form is 'frog', cited to range sources."),
    "C04": dict(grade="established",
        claim="The wood frog is the best-studied freeze-tolerant vertebrate, not the most cold-hardy.",
        detail="The Siberian salamander, Salamandrella keyserlingii, tolerates 45 days at -35 °C; 40% of adults survived 3 days at -50 °C and 80% of under-yearlings survived -55 °C. It uses glycerol, not glucose.",
        refs=["P40", "P68"],
        caution="Replaces the earlier claim that the wood frog is 'the most extreme freeze-tolerant vertebrate', which the salamander data refute."),
    "C05": dict(grade="supported",
        claim="Laboratory freezing has been tested to about two months; wild frogs stay frozen about seven.",
        detail="Alaskan frogs endured a two-month bout at -4 °C in the laboratory; Larson et al. summarise the laboratory limit as two months with about 50% survival. Longer laboratory freezes have simply not been run.",
        refs=["P18", "P19"],
        caution="Earlier wording ('often fatal beyond two months') went past the data. Why field frogs outlast laboratory frogs is open (gap G02)."),
    "C07": dict(refs=["P38", "P69"],
        detail="Stated in the 2021 Storey review; Layne, Lee & Heil (1989) recorded the heart stopping near the completion of ice formation, about 20 hours after freezing began.",
        caution="No primary source found for the 15-hour lower bound. The more precise kinetics in earlier materials (maximum at 24 h, half-time 6.5 h, 2%/h) remain unconfirmed and should not be printed as data."),
    "C09": dict(grade="supported", refs=["P05", "P26"],
        caution="The primary nucleator paper (P05) has not been re-read; the 2017 review states the finding."),
    "C10": dict(grade="supported",
        caution="One study, fitted to liver only. Nothing equivalent exists for kidney, heart or brain (gap V30). The independent pass of 28 Nov 2026 could not find this paper online and its DOI is not recorded: add the DOI before print."),
    "C11": dict(grade="supported",
        claim="Frozen frogs show no heartbeat, breathing or circulation.",
        detail="The heart accelerates and then stops near the end of ice formation (Layne, Lee & Heil 1989). 'No detectable brain activity' appears in a Storey-lab review, not in a primary measurement.",
        refs=["P69", "P26"],
        caution="The brain-activity clause was dropped: no primary EEG or neural recording of a frozen wood frog was found. That measurement is itself a fundable gap."),
    "C13": dict(grade="supported",
        caution="One study (Storey & Storey 1986). The independent pass could not locate it online; the editors' earlier reading stands until re-checked. This is the main time-course constraint on the whole-frog model."),
    "C14": dict(grade="supported",
        claim="Within a minute of freezing the heart rate nearly doubles, and within four minutes blood glucose is about tenfold higher.",
        detail="Heart rate rose to about 8 beats/min within 1 min of the onset of freezing (Layne, Lee & Heil 1989). Blood glucose reached 16 µmol/mL within 4 min of nucleation, about tenfold, and roughly 100-fold over the following hours (Storey & Storey 1985).",
        refs=["P69", "P70"],
        caution="Replaces an unverified claim that glucose rises '40- to 60-fold within five minutes'. That figure has no primary source (E31). The propranolol block remains unverified."),
    "C18": dict(claim="Repeated autumn freeze-thaw cycles raise cryoprotectant levels in peripheral tissues above what a single freeze achieves.",
        detail="Three cycles between -4 and 0 °C greatly increased glucose delivery to skeletal muscle (not urea), but were not essential for high glucose mobilisation. Field frogs carried 13×, 10× and 3.3× more glucose in muscle, heart and liver than laboratory-frozen frogs.",
        refs=["P22", "P19", "P25"],
        caution="Costanzo 2015 says cycling is not essential to glucose mobilisation; Larson 2014 treats it as a main driver of extreme tolerance. Both are reported here."),
    "C21": dict(grade="supported",
        claim="Urea inhibits glucose transport through wood frog GLUT2 in vitro, and Alaskan frogs stay hyperglycaemic for at least five days after thaw; whether one causes the other is untested.",
        detail="150 mM urea strongly inhibited 3-O-methylglucose transport through wood frog GLUT2 expressed in Xenopus oocytes. Alaskan frogs still had 85 ± 13 µmol/mL plasma glucose 5 days after thaw, the last time point measured.",
        refs=["P71", "P72", "P18"],
        caution="Earlier materials stated the mechanism as fact (E33). It is a hypothesis built on an oocyte result."),
    "C22": dict(grade="unverified",
        caution="Rests on King, Rosholt & Storey (1993), which neither the editors nor the independent pass has re-read; the '4.7-fold' figure in earlier materials (E32) is untraceable until it is. Do not print a number."),
    "C24": dict(grade="supported",
        claim="After thawing the heart is the first function to return, within about an hour; breathing and reflexes follow, and normal behaviour returns in about one to two days.",
        detail="Layne & First (1991): cardiac function returned first, then breathing, then hind-leg reflexes; not every frog had recovered by the end of a 3-4 h observation. Costanzo et al. (2015) report normal behaviour at about 30 h. Liver glycogen was partly restored by day 5 in Alaskan frogs.",
        refs=["P73", "P69", "P22", "P18"],
        caution="Replaces the unverified intervals '1-2 h, 8-24 h' (E35). The 8-24 h coordination window has no primary source."),
    "C25": dict(grade="supported",
        caution="Antioxidant and chaperone defences do rise during anoxia and freezing. 'Anticipation' is an interpretive framework (preparation for oxidative stress), not a measured causal fact."),
    "C31": dict(detail="Homologues of FR10 and Li16 have since been found in the plateau frog Rana kukunoris (83.3% identity), and a structural FR10 homologue (drp10) in Xenopus. 'No homologues outside frogs' still holds; 'unique to the wood frog' does not.",
        caution="Accessions: fr10 UniProt Q91335 (EMBL U44831); li16 Q9DG71 (AF175980); fr47 Q8JGN4 (AY100690). Earlier materials gave AY100690 for li16 (E24, E39)."),
    "C32": dict(grade="supported",
        caution="Single study, weak effect: 30 µM Fr10 gave about a 40% smaller mean ice grain in a splat assay, described by its authors as low-level activity."),
    "C35": dict(detail="Assembly GCA_028564925.1 (aRanSyl1.merge), chromosome level, 5,150,352,190 bp, scaffold N50 611 Mb, submitted by the Vertebrate Genomes Project (G10K), released 9 Feb 2023, BioProject PRJNA910823. NCBI lists no annotation. Confirmed by a live NCBI Datasets query on 28 Nov 2026.",
        refs=["P56", "D01"],
        caution="The independent research pass reported no assembly because its access to NCBI Datasets was refused; the live query settles it. An unannotated genome in the best-studied freeze-tolerant vertebrate is a gap worth naming."),
    "C36": dict(detail="Supercooled, not frozen, at -6 °C with PEG and 3-O-methylglucose: 100% survival after 72 h and 58% after 96 h, with subnormothermic perfusion before transplant."),
    "C37": dict(caution="As of November 2026 no human has received a subzero-preserved whole organ (C53)."),
    "C39": dict(caution="Rat. A 2026 preprint reports a pig kidney vitrified for 366 days that produced urine on a perfusion machine, and transplanted pig kidneys stored 1-7 days observed for 2 h; not peer reviewed (P77)."),
    "C40": dict(caution="'Without cryoprotectants' means without permeating cryoprotectants; PEG is present. Pig kidneys held at -4 °C for up to 72 h have been auto- and allotransplanted, reported in a 2026 conference abstract (P78), not a full paper."),
    "C42": dict(grade="supported",
        claim="Static cold storage limits liver preservation to about 8-10 hours.",
        detail="Ozgur et al. (2024) state that static cold storage at 4 °C imposes an 8-10 h limit for liver. For kidney, an assumed limit of 18-24 h is quoted in press coverage.",
        refs=["P53"],
        caution="The founders' '4-6 hours for hearts' figure is still unsourced and must not be printed until a transplant registry or society source is found."),
    "C46": dict(grade="supported",
        caution="Engineered liver tissue and organoids, not organs. The outcome of the flight scheduled for February 2025 has not been confirmed, and Space Tango's role is unverified."),
    "C47": dict(detail="No study found has flown wood frogs or tested their freeze tolerance in orbit. A freeze-capable frog has flown: the Japanese tree frog Hyla japonica spent 8 days on Mir in 1990, but was never frozen there.",
        caution="Open question, study ST10. The honest claim is that this is unexplored, not that the frog is the route to human deep-space travel."),
    "C48": dict(detail="Live queries on 28 Nov 2026: ten keyword searches of the NSF Award API and eight of NIH RePORTER, restricted to awards ending after that date, found none that names the wood frog, Rana sylvatica, Lithobates sylvaticus or freeze tolerance. The one active NSF award involving wood frogs (F07) studies disease ecology.",
        refs=["F07", "F22", "F23"],
        caution="Absence of evidence from two databases on one date. Re-run before print; the radar does this weekly."),
    "C49": dict(claim="Kenneth Storey, whose laboratory produced most of the defining biochemistry, died in 2025.",
        detail="Recorded by the Storey Lab site ('1949-2025') and the Canadian Society of Zoologists' notice of 25 July 2025.",
        refs=["L01"],
        caution="The exact date (5 July 2025) rests on Wikipedia alone and has been removed from the text. The status of other founding researchers was not verified and is no longer claimed (E44)."),
    "C50": dict(detail="Live counts, 28 Nov 2026: iNaturalist holds 76,614 wood frog observations by 29,789 observers (70,695 research grade). GBIF holds 107,851 occurrence records (59,186 human observations, 46,907 preserved specimens), the largest share from iNaturalist.",
        refs=["CS01", "CS03", "CS06", "D10", "D11"],
        caution="Counts drift daily; the lab console fetches them live."),
}

NEW = [
    dict(id="C51", domain="Ecology and limits", grade="supported",
         claim="Current taxonomic authorities list the wood frog as Boreorana sylvatica; Lithobates sylvaticus and Rana sylvatica remain in wide use.",
         detail="ITIS (TSN 173440) gives Boreorana sylvatica (LeConte, 1825) as valid, citing Amphibian Species of the World 6.2 (15 Sep 2025); the combination was introduced by Dubois, Ohler & Pyron (2021). NCBI (TaxID 45438) and GBIF (key 2427072) still use Lithobates sylvaticus.",
         refs=["D05"], chapter=1,
         caution="Search all three names. The radar and the database console do."),
    dict(id="C52", domain="Genes and epigenetics", grade="established",
         claim="Predicted structures for the frog-specific freeze proteins are low-confidence for Fr10 and Fr47.",
         detail="AlphaFold DB global pLDDT: Fr10 (Q91335, 90 aa) 52.3; Fr47 (Q8JGN4, 390 aa) 50.5; Li16 (Q9DG71, 115 aa) 77.6. Reference proteins score higher: human GLUT2 86.6, GLUD1 90.2.",
         refs=["D13"], chapter=8,
         caution="Low pLDDT can mean intrinsic disorder or simply no evolutionary depth for the alignment. Test the disorder hypothesis before planning structure-guided design."),
    dict(id="C53", domain="Translation", grade="supported",
         claim="No human has yet received a subzero-preserved whole organ; the 2025-2026 records are in pigs or in human kidneys tested outside the body.",
         detail="Discarded human kidneys held at -15 °C for 3 days (n = 3) or 10 days (n = 2) were assessed by a 2 h simulated transplant (abstract and preprint). Pig kidneys were transplanted after 72 h of isochoric supercooling (abstract) and a vitrified pig kidney was perfused after 366 days (preprint).",
         refs=["P76", "P77", "P78"], chapter=12,
         caution="Mostly abstracts, preprints and press releases. Grade each as preliminary until a full paper appears."),
    dict(id="C54", domain="Genes and epigenetics", grade="established",
         claim="The wood frog's public sequence data is large enough to reanalyse rather than merely cite.",
         detail="NCBI lists 818 SRA runs across 17 BioProjects for TaxID 45438, and UniProtKB 201 entries; a 2026 liver RNA-seq time course across one freeze-thaw is deposited as PRJNA1247543.",
         refs=["D08", "D09", "P74"], chapter=8,
         caution="Counts from live queries on 29 Nov 2026 (Claude Science). The relevance of each BioProject has not been triaged."),
    dict(id="C55", domain="Genes and epigenetics", grade="supported",
         claim="In liver, the largest number of genes change at full freeze, and immunity, heat-shock and antioxidant genes rise on thaw.",
         detail="Connecticut wood frogs, liver RNA-seq across a single freeze-thaw, with a de novo transcriptome.",
         refs=["P74"], chapter=8,
         caution="One study, one population, one tissue."),
    dict(id="C56", domain="Funding and field", grade="supported",
         claim="Most molecular findings on wood frog freeze tolerance come from a single laboratory and have not been independently replicated.",
         detail="The microRNA, methylation, histone and antioxidant work comes almost entirely from the Storey laboratory, which closed with Kenneth Storey's death in 2025.",
         refs=["L01", "P26", "P55"], chapter=16,
         caution="This is a replication risk, stated openly. Independent replication is a fundable programme in its own right (ST11)."),
    dict(id="C57", domain="Funding and field", grade="established",
         claim="Federal money for subzero organ preservation is substantial and active.",
         detail="NSF ATP-Bio (EEC-1941543): $41,861,056 obligated, 1 Sep 2020 to 31 Aug 2030. NIH RePORTER lists at least ten active awards on vitrification, nanowarming, supercooling and isochoric preservation, including SBIR Phase II awards to Sylvatica Biotech, X-Therma and Expanse Bio.",
         refs=["F01", "F23", "F24", "F25", "F26", "F27", "F28", "F29", "F30", "F31", "F32"], chapter=16,
         caution="Live queries on 28 Nov 2026. The money funds engineering; none of it funds the animal (C48)."),
]


NEW += [
    dict(id="C58", domain="Cryoprotectants", grade="contested",
         claim="Autumn freeze-thaw cycling is required for the extreme freeze tolerance of northern wood frogs.",
         detail="Larson et al. (2014) treat repeated natural freeze-thaw as a main driver of the high tissue glucose seen in the field; Costanzo et al. (2015) found cycling increased peripheral glucose but was not essential to high glucose mobilisation.",
         refs=["P19", "P22"], chapter=3,
         caution="Both positions rest on Alaskan frogs. The experiment that would settle it, cycled against uncycled animals frozen for field-length periods, has not been run."),
    dict(id="C59", domain="Translation", grade="unverified",
         claim="Donor hearts last 4-6 hours in static cold storage.",
         detail="Widely repeated, including in the founders' pitch materials. Neither the corpus nor the independent pass found a primary or registry source.",
         refs=[], chapter=12,
         caution="Do not print until a transplant registry, society guideline or clinical study is cited."),
    dict(id="C60", domain="Ecology and limits", grade="open",
         claim="Whether the greater freeze tolerance of northern populations is genetic or environmental.",
         detail="Alaskan frogs survive about -16 °C in the laboratory against about -3 to -6 °C for temperate frogs, but common-garden or reciprocal experiments separating inheritance from conditioning have not been reported.",
         refs=["P18", "P19", "P74"], chapter=1,
         caution="The 2026 liver transcriptome study calls for exactly these between-population comparisons."),
]


def apply_amendments(claims):
    by = {c["id"]: c for c in claims}
    for cid, changes in AMEND.items():
        c = by[cid]
        before = {k: c.get(k) for k in ("grade", "claim") }
        for k, v in changes.items():
            c[k] = v
        hist = {"date": "2026-11-28", "by": AUDIT}
        if before["grade"] != c["grade"]:
            hist["grade_before"] = before["grade"]
        if before["claim"] != c["claim"]:
            hist["claim_before"] = before["claim"]
        c.setdefault("history", []).append(hist)
    for n in NEW:
        n = dict(n)
        n["history"] = [{"date": "2026-11-28", "by": AUDIT, "note": "added"}]
        claims.append(n)
    return claims


GRADES = {
    "established": "Multiple independent measurements, or one definitive study with nothing contradicting it in the corpus. State plainly.",
    "supported": "One good study, or several consistent but partial ones. State with its source.",
    "contested": "Sources disagree or the literature debates it. State both sides.",
    "unverified": "Appears in earlier materials or secondary sources; no primary source confirmed. Do not state as fact.",
    "open": "Nobody knows. These are the research questions.",
}

if __name__ == "__main__":
    apply_amendments(C)
    for c in C:
        c.setdefault("caution", "")
    meta = {
        "updated": "2026-11-28",
        "grades": GRADES,
        "note": ("The evidence ledger: every substantive claim in the book, graded by how well the corpus "
                 "supports it. Chapters cite claim IDs, so a chapter can never be more confident than its "
                 "evidence. The daily research agent proposes changes to grades when new work lands."),
    }
    path = os.path.join(ROOT, "data", "claims.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "items": C}, f, ensure_ascii=False, indent=1)
    counts = {}
    for c in C:
        counts[c["grade"]] = counts.get(c["grade"], 0) + 1
    print(f"claims.json: {len(C)} claims", counts)
