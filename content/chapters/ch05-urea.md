---
title: The second shield
slug: ch05-urea
kind: chapter
number: 5
kicker: Part II · The chemistry
summary: Urea is a waste product and a protein denaturant. The wood frog uses it as a cryoprotectant, and the one clean dose-response experiment in this corpus says it works.
---

## An unlikely molecule

Urea is what vertebrates make to get rid of nitrogen. It is also, at high concentration, a
protein denaturant &mdash; laboratories use molar urea to unfold proteins on purpose. It is an
odd thing to accumulate deliberately.

The wood frog accumulates it deliberately.

{{claim-box: C15}}

Through autumn, the animal conserves urine. Plasma urea rises from around 10 mM to 65 mM in
field animals, 90 mM or more under dry laboratory conditions [@P11], and in subarctic animals
to 85 µmol/mL when hydrated and nearly 187 µmol/mL when water is restricted [@P22]. Deny a
frog water in autumn and it builds a bigger shield.

## The experiment that settles it

Most of this book's claims rest on correlations: frogs that survive better have more of
something. Correlation in comparative physiology is weak evidence, because populations differ
in a hundred ways at once.

One study did the clean version.

{{claim-box: C16}}

Load frogs with urea to about 70 µmol/mL, freeze them at &minus;4 °C, and 100 per cent survive.
Load matched animals with saline instead, and 64 per cent survive [@P12]. Same species, same
protocol, one variable, a dose and a response.

:::key
This is the most causally clean result in the corpus. It does not merely show that urea
correlates with freeze tolerance; it shows that adding urea *causes* better survival. Nothing
else in this book &mdash; not glucose, not Fr10, not Li16 &mdash; has an equivalent experiment
behind it in whole animals.
:::

It is worth sitting with that, because it reorders the usual story. Glucose gets the attention:
it is dramatic, it surges, it reaches absurd concentrations. Urea is quiet, accumulates over
months, and is the one with the controlled trial.

## Why two cryoprotectants

Having both is not redundancy. They do different jobs on different schedules.

| | Glucose | Urea |
|---|---|---|
| **When** | Hours after nucleation | Months before, through autumn |
| **Source** | Liver glycogen, newly broken down | Nitrogen waste, retained |
| **Distribution** | Delivered by circulation while it lasts | Already everywhere, equilibrated |
| **Cost** | A winter's energy reserve | Not excreting |
| **Risk if wrong** | Delivery fails when circulation stops | Protein denaturation at high levels |

Urea's great advantage is that it does not depend on the plumbing. By the time ice starts, it
is already distributed through every compartment. Glucose has to race. If a frog's glucose
surge is slow or its circulation fails early, urea is what the distant tissues have.

One further property is often attributed to urea and should not be.

{{claim-box: C21}}

No primary source was located for the claim that urea inhibits GLUT-2 after thawing and keeps
northern frogs hyperglycaemic for days. It is a mechanistically plausible story &mdash; a brake
on glucose clearance would explain why thawed animals stay sugary &mdash; which is exactly why
it needs a source before it is repeated.

Beyond lowering the freezing point, urea has effects that glucose does not. At the
concentrations the frog reaches, it stabilises membranes and reduces the leakage of cell
contents &mdash; lactate dehydrogenase, creatine kinase, haemoglobin &mdash; during freezing
[@P11]. This matters because colligative protection alone would not explain the
dose-response above: the molar contribution of 70 µmol/mL of urea to freezing-point depression
is small. Something else is happening at the membrane.

You can see the colligative part of the argument directly:

{{lab: cocktail}}

Set glucose to 0.25 M and urea to 0.09 M, roughly a frozen Alaska frog, and watch what the
melting point does. Then set urea to zero and put the same osmolality in as glucose. The ice
curve barely moves. Whatever urea adds, the panel above cannot see it &mdash; which is a useful
demonstration of a model's limits.

## The mystery solute

While measuring urea in winter Alaska frogs, two studies found something else.

{{claim-box: C19}}

Roughly 75 mOsm per kilogram of plasma osmolality that is not urea, not glucose, and not
accounted for by the usual ions [@P22; @P18]. In the best-studied freeze-tolerant vertebrate,
in the population with the most extreme phenotype, a measurable fraction of the osmotic
defence is a compound nobody has named.

:::gap
Identifying it is a bounded project: plasma from winter Alaska animals, mass spectrometry,
comparison with summer plasma and with temperate animals. The methods are routine. The result
would either reveal a third cryoprotectant or close a loose end that has been open for a
decade.
:::

## Retuning the enzyme that makes it

Making urea requires ammonium, and ammonium comes largely from glutamate, processed by
glutamate dehydrogenase. In frozen frogs that enzyme is not merely more abundant &mdash; it is
a different enzyme in its behaviour.

{{claim-box: C29}}

Thirty-nine per cent more catabolic activity at 22 °C, a quarter more maximum velocity at
5 °C, roughly 60 per cent lower Michaelis constants for both glutamate and NAD⁺, and much less
inhibition by GTP [@P27]. The protein's sequence has not changed. What changed is its chemical
decoration: less acetylation, less ADP-ribosylation, more lysine methylation.

This is a theme worth naming because it recurs in [chapter 7](ch07-genes.html). When a frozen
animal needs an enzyme to behave differently, it does not transcribe a new gene and wait for
translation. It modifies the protein it already has. Post-translational modification is fast,
reversible and cheap, and in an animal whose protein synthesis is about to stop for seven
months, those three properties are everything.

:::note
For a preservation engineer this is a slightly uncomfortable finding. A gene you can clone and
express. A pattern of reversible chemical marks across an existing proteome is not a thing you
can transfect into a mammalian cell. If much of the frog's advantage lives in post-translational
regulation rather than in novel proteins, the translational route gets harder, and the honest
version of the thesis in [chapter 11](ch11-operating-room.html) has to account for that.
:::
