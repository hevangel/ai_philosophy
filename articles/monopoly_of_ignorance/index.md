# The Monopoly of Ignorance in Artificial Intelligence

*Research current through December 21, 2026. Contemporary executives and frontier laboratories are intentionally anonymized in the essay. Primary-source citations remain clickable; their underlying bibliographic metadata may therefore reveal identities. This convention preserves verifiability without turning a philosophical argument into a personality dispute.*

## The machine in the laboratory

A curious vocabulary has entered the philosophy of artificial intelligence. Frontier language models are said to be grown rather than built. Their internal activity is discussed in terms of neurons, synapses, thoughts, brains, psychology, and even a prospective "MRI for AI." One major laboratory recently titled an interpretability study *On the Biology of a Large Language Model*. Its public explanation says that its researchers take inspiration from neuroscience, use an artificial "microscope," and investigate the model's "AI biology." An influential executive at the same laboratory has written that advanced AI systems are "grown rather than built" and proposed interpretability as something like a brain scan capable of detecting deception, power-seeking, and other undesirable tendencies.

These metaphors are not foolish. Neural networks really are trained rather than instruction-by-instruction programmed, and neuroscience has produced useful experimental techniques for studying distributed representations. The laboratory in question has obtained genuine results by intervening on internal representations and tracing computational pathways, while explicitly warning that its present tools capture only a fraction of a model's computation and require hours of human interpretation even for short prompts.

The philosophical problem begins only when a productive metaphor quietly becomes an ontology.

A biological brain is a naturally evolved object to which investigators arrive late. They do not possess its source specification, cannot duplicate an individual brain exactly, cannot restore it perfectly to a previous state, cannot record every microscopic operation, cannot freely replace arbitrary connections, and cannot run millions of controlled copies under identical initial conditions. A trained artificial neural network is different. Its architecture is specified mathematically; its parameters are stored numerically; its forward computation consists of known operations; activations can be instrumented; weights can be altered; checkpoints can be copied; and controlled interventions can be repeated. Formal-verification researchers emphasize precisely this paradox: deep networks are compositions of comparatively simple arithmetic operations, yet proving nontrivial input-output properties about them can be extremely difficult.

This distinction is essential. Execution-level access is not semantic understanding. Possessing every weight does not tell a human what a billion-dimensional computation means. Being able to reproduce an execution does not by itself yield a useful causal theory of why one behavior rather than another emerged. Nor does knowledge of the model's arithmetic imply that every safety property is computationally tractable to establish. Neural-network verification faces severe scalability problems; some general verification problems for sufficiently expressive computational systems encounter undecidability, while even restricted verification problems can be computationally intractable.

Nevertheless, there remains a categorical difference between not knowing what physical process is taking place and knowing exactly what numerical process is taking place while lacking an adequate abstraction of it. The first resembles biology. The second resembles computer science.

Gilbert Ryle's notion of the category mistake is useful here. Ryle described philosophical confusion arising when something is assigned to the wrong logical category—for example, treating "the university" as though it were one more building alongside the library and colleges. The danger in contemporary AI discourse is subtler: because neural networks borrowed biological terminology, the epistemology appropriate to organisms can be imported into the epistemology of engineered computation.

Call this the biologist's fallacy: inferring from the fact that an engineered system was produced by a learning process, rather than specified connection by connection, that its opacity should be understood principally by analogy with the opacity of biological cognition.

The fallacy is not the use of biology. It is forgetting when the analogy ends.

This criticism cannot responsibly be reduced to biography. The unnamed executive whose rhetoric provides the clearest example was academically trained in physics and biophysics, worked on neuroscience and biomedical research, but later accumulated substantial machine-learning experience and helped lead the development of important early large language models. It would therefore be absurd to argue that he "does not understand computers" merely because his doctorate was not in computer science. That would be the genetic fallacy in nearly textbook form.

The more interesting proposition is Kuhnian. Thomas Kuhn argued that disciplinary paradigms shape what practitioners count as a legitimate problem, which instruments appear appropriate, and what constitutes an adequate solution. Different intellectual formations can therefore generate different descriptions of the same object without either side being ignorant of its basic facts.

One researcher sees a mysterious artificial organism requiring an MRI. Another sees an automatically synthesized numerical program requiring better debuggers, abstractions, specifications, instrumentation, test harnesses, causal interventions, and verification techniques.

The disagreement is not over whether the model is difficult.

It is over what kind of difficulty it is.

## From opacity to epistemic debt

The language of mystery has a moral consequence. If opacity is treated as an intrinsic feature of artificial intelligence, then ignorance begins to look like fate. If opacity is instead partly an engineering condition produced by rapid scaling, inadequate tools, limited access, and resource allocation, then ignorance becomes something for which institutions can bear responsibility.

Software engineering already possesses a useful analogy: technical debt. A team can increase short-term velocity by postponing documentation, testing, architectural cleanup, or reliability work, but the deferred work does not disappear. It accumulates as debt.

Frontier AI may be accumulating epistemic debt: the gap between the capabilities institutions create and the understanding, verification, and control they possess over those capabilities.

There is unusually revealing evidence here because one frontier laboratory voluntarily measured its own compute allocation. In a one-week snapshot, approximately 6 percent of compute used for AI research and development was classified as safety work; approximately 12 percent of compute devoted to AI-driven AI R&D was classified as safety. The laboratory explicitly cautioned that these percentages are an imperfect measure because safety research is often researcher-intensive rather than compute-intensive, excluded mixed-purpose work under its conservative counting method, and did not include a separate comparable quantity used for safeguard classifiers. It proposed that developers publish comparable measures with third-party checking.

The intellectually responsible conclusion is therefore not that "only six percent was spent on safety." Compute share is not budget share; one measured week is not an annual allocation; interpretability is not synonymous with all safety research; and money cannot purchase scientific breakthroughs on demand. The evidence does not establish stinginess, bad faith, or motive. It establishes something more useful: allocation is measurable, choices are being made, and the institution itself regards resource allocation as relevant enough to safety to propose reporting it publicly.

That fact transforms the ethical question.

Suppose a developer repeatedly says that its systems are advancing faster than its ability to understand them. It cannot simultaneously treat the rate at which it advances those systems as a law of nature. Capability progress is the result of decisions: hiring researchers, purchasing compute, selecting projects, scaling training, deploying products, and committing capital. A recent corporate filing from the laboratory at issue states that substantial continuing investment in compute is necessary and identifies intelligence, capability, and customer adoption as key measures of progress. The point is not sinister; it is corporate reality. But corporate reality means that capability growth and interpretability growth compete for scarce resources and managerial attention.

Epistemic debt becomes morally significant when three conditions coincide: the institution has reason to believe that ignorance creates serious risk; it has some capacity to reduce that ignorance or slow the activity generating it; and it continues generating the risk while presenting ignorance as a reason others should defer to its judgment.

The literature on culpable ignorance is helpful without being decisive. Philosophers disagree about precisely when ignorance excuses wrongdoing, but a recurrent idea is that ignorance may cease to excuse when an agent is responsible for failing to acquire information it knew it ought to obtain.

Applied to AI, the claim must remain modest. No company can be obligated to know what is scientifically unknowable. It can, however, be obligated to demonstrate that its ignorance is not merely conveniently underfunded.

Hans Jonas's technological ethics deepens the point. His central insight was that technologies capable of affecting distant people and future generations enlarge the domain of responsibility along with the domain of power. The greater the claimed consequences of one's technology, the less plausible it becomes to invoke ordinary commercial discretion as a sufficient ethical standard.

There is thus an uncomfortable proportionality principle:

The more extraordinary the danger a developer attributes to its own technology, the more extraordinary the evidence it owes society that understanding and control have not been subordinated to acceleration.

## The monopoly of ignorance

Epistemic debt becomes stranger when joined to proprietary control.

If a research group says, "We do not understand this system adequately," there are two obvious responses. It can increase its own efforts. Or it can enlarge the community permitted to investigate the system.

Scientific culture has traditionally attached epistemic value to the second strategy. Robert Merton's idealized norms of science included communalism—the sharing of scientific knowledge—and organized skepticism, the institutionalized exposure of claims to criticism. Popper similarly emphasized attempts to falsify rather than merely confirm one's theories. Hayek, writing in another context, argued that useful knowledge is dispersed among many people and cannot simply be presumed to exist inside a central authority.

None of these thinkers wrote about model weights, and none supplies an automatic argument for publishing a frontier model on the internet. Their combined lesson is narrower: there is epistemic danger in allowing the institution making a claim to monopolize the evidence by which the claim could be challenged.

Contemporary practice demonstrates that there is a spectrum between complete secrecy and indiscriminate release. Rival frontier laboratories have released open-weight model families, interpretability toolkits, and research artifacts permitting outsiders to inspect and modify substantial neural networks. One released a frontier-level weight-accessible family while explicitly arguing that distributed access can improve safety and prevent concentration of power. Another released open-weight reasoning models under a permissive license after performing capability evaluations. A third maintains an open model family and has released layer-by-layer sparse-autoencoder and transcoder tools designed for independent interpretability research. Another released the weights and inference code of an earlier large model.

These examples should not be romanticized. Open weights are not necessarily "open source" in the stronger sense of access to the data information, training code, processing pipeline, and other ingredients needed to study or reproduce development; the Open Source Initiative's current definition makes this distinction explicit. Nor have these laboratories generally opened their most capable flagship systems.

More importantly, opacity is not a concern peculiar to the laboratory being criticized. A rival laboratory states openly that neural networks remain difficult to understand and describes mechanistic interpretability as an attempt to reverse-engineer model computation. Another says the internal workings of language models can remain mysterious even to their trainers. The claim that only one AI laboratory acknowledges this problem is therefore false.

What is distinctive is the conjunction of rhetoric, claimed stakes, and control.

The more insistently an institution tells the public that understanding the internal mechanisms of frontier AI is urgently necessary for civilization's safety, the more conspicuous its decision becomes to reserve the most informative object of study largely to itself.

The dry irony writes itself: humanity is apparently confronted with a machine too inscrutable for its creators to comprehend, but fortunately not so inscrutable that its creators are willing to surrender exclusive custody of it.

Yet fairness requires acknowledging substantial counterevidence. The laboratory at issue has open-sourced circuit-tracing tools for use on open-weight models. More importantly, in 2026 it began giving an independent evaluation organization employee-like access, developed tiered relationships with additional external evaluators, and publicly advocated laws requiring embedded independent evaluators across frontier developers. Its proposal says such evaluators should receive access to internal models, relevant records, staff, compute, and publication rights, subject to safeguards for genuinely sensitive material.

It also maintains a responsible-scaling framework, publishes periodic risk reports, uses external review, and has a governance structure involving an independent trust with unusual powers over board composition.

Consequently, the strongest criticism is no longer "you refuse outside scrutiny." That claim would be outdated.

The stronger criticism is: how much outside scrutiny is adequate to the epistemic authority you claim?

A small number of embedded evaluators are not equivalent to a scientific commons. Publication rights remain constrained by legitimate security and confidentiality requirements. Architecture information may still require internal approval. The laboratory itself describes embedded evaluation as experimental.

That is genuine progress. It is also an admission of the principle: private knowledge claims about public risk require independent access.

## Why the engineering analogy is not enough

A critic who stops here risks becoming guilty of the opposite simplification: assuming that because an LLM runs on GPUs, ordinary software-engineering assurance must therefore be sufficient.

That conclusion does not follow.

Traditional programs are usually written to implement relatively explicit specifications. Large learned models acquire distributed representations and generalized behavioral strategies from data and optimization. Their input spaces are enormous, their useful behaviors are open-ended, and the relevant safety properties—"will not strategically deceive operators," for example—are far harder to specify formally than "this arithmetic routine never overflows." The field of neural-network verification exists precisely because known numerical operations do not make system-level behavioral guarantees easy.

Dijkstra's classic observation that testing can reveal the presence of bugs but not prove their absence is especially relevant. Testing more prompts cannot establish universal safety. Formal methods can sometimes prove carefully specified properties, but present techniques do not scale to complete verification of general-purpose frontier foundation models.

Nor does interpretability necessarily solve this. Current circuit-tracing techniques may identify causally relevant structures yet still provide incomplete descriptions. Explanations can themselves be artifacts of the interpretability method. A sufficiently capable model may behave differently under evaluation, and behavioral evaluations may under- or over-elicit capabilities. The laboratory at issue has publicly acknowledged both interpretability limitations and gaps in some past capability-elicitation procedures.

The "LLM is just software" slogan is therefore correct at the level of ontology and insufficient at the level of assurance.

A Boeing flight-control program is "just software" too. That does not imply that proving an aircraft safe is trivial. Engineering is not the denial of complexity; it is the discipline of converting complexity into explicit requirements, evidence, margins, failure analysis, independent review, and bounded claims.

That is why emerging AI governance increasingly borrows ideas from safety engineering. NIST recommends test, evaluation, verification, and validation processes with explicit uncertainty and independent review. Frontier-AI researchers have proposed safety cases: structured claims about safety supported by arguments and evidence. The United Kingdom's AI Security Institute emphasizes both their promise and their present limitation: the field does not yet know how to construct complete, robust safety cases for the most advanced systems.

This is the most charitable reconstruction of the biological rhetoric. "MRI" need not mean that the model is literally organism-like. It may simply express a need for richer observational tools where behavioral testing is inadequate. Under that interpretation, neuroscience is an analogy for instrumentation, not metaphysics.

The criticism survives, but becomes sharper: use every useful microscope you like; just do not confuse the need for better tools with evidence that an engineered computation has acquired nature's epistemological privileges.

## The strongest case for secrecy and speed

Any serious critique of proprietary frontier AI must confront the dual-use problem.

Publishing powerful model weights can be irreversible. Once weights escape, access controls cannot be restored globally. Models can be fine-tuned, safeguards removed, and capabilities repurposed. Current frontier safety frameworks explicitly treat biological, chemical, cyber, autonomous-R&D, and model-exfiltration risks as domains requiring special precautions. One rival developer's open-weight release process, for example, included tests designed to assess whether malicious fine-tuning could push its model across defined dangerous-capability thresholds.

Consequently, "open-source it and let smarter people fix it" is not a complete policy. Openness produces positive epistemic externalities—more researchers, more replication, more adversarial scrutiny—but can also produce capability externalities by giving dangerous technology to actors interested in something other than interpretability.

Competition adds another complication. A developer that unilaterally slows may lose talent, revenue, capital, or strategic influence to competitors with weaker safety commitments. Commercial success may also finance safety work; the laboratory's unusual governance documents explicitly argue that frontier technical competence and commercial viability can support effective safety research.

Finally, complete mechanistic understanding may simply be unnecessary. Society safely operates many systems that are not understood at the level of every microscopic causal contribution. Reliability can arise from layered defenses, containment, monitoring, redundancy, restricted permissions, operational limits, and empirical testing. The appropriate standard may be sufficient evidence for a bounded safety claim rather than omniscience.

This is where the biological argument can escape its strongest critic.

But escape is not free.

If complete understanding is unnecessary, then the executive must stop using incomprehensibility as a privileged source of authority. If public release is too dangerous, he must permit serious independent access through secure alternatives. If competition makes slowing impossible, then claims of voluntary stewardship must yield to collective rules. If safety is genuinely paramount, resource allocation must reveal that priority.

A philosophy becomes credible when it survives contact with opportunity cost.

## Escape routes and their price

The unnamed executive has several intellectually coherent ways out of the apparent contradiction. None requires conceding that interpretability is useless, that frontier AI is safe, or that unrestricted open release is wise. Each does, however, require surrendering something valuable.

| Escape route | What must be done | What must be sacrificed |
| --- | --- | --- |
| Spend | Commit a substantially larger, transparently defined share of relevant research resources to interpretability, verification, control, safety engineering, and independent replication; publish stable denominators, audited allocation methods, milestones, failures, and time-series data rather than one-off percentages. | Compute, researcher time, capital, and the opportunity cost of capability work that could otherwise improve products or train larger successors. |
| Share | Give qualified outsiders graduated white-box access: secure research enclaves, reproducible checkpoints, activation access, intervention tools, training documentation where safe, and eventually public weights for systems whose marginal release risk is acceptably low. Make denial of requested access reviewable by a genuinely independent body. | Exclusive epistemic control, some intellectual-property advantage, administrative convenience, and a nonzero increase in information-security and capability-diffusion risk. |
| Slow | Precommit to slowing or freezing scaling, internal autonomous-R&D deployment, or public deployment when independently specified understanding or control thresholds are not met. Make the thresholds difficult for management to revise opportunistically. | First-mover advantage, release cadence, revenue opportunities, valuation narratives, talent momentum, and potentially market share. |
| Verify | Explicitly abandon the claim that comprehensive mechanistic understanding is a prerequisite for safety and instead build rigorous safety cases from containment, capability evaluations, interpretability evidence, adversarial testing, monitoring, access controls, red-team results, incident data, and independent audits. State precisely what is and is not established. | The rhetorical force of "we alone know how mysterious this is"; certainty; expansive claims about safety; and the intellectual prestige of treating interpretability as the unique gateway to trustworthy AI. |
| Refrain | If neither understanding, external scrutiny, containment, nor evidence can reduce a claimed catastrophic risk below an independently defensible threshold, do not deploy or scale that system. | Growth, prestige, strategic position, sunk investment, and perhaps the most commercially valuable technology the institution has ever produced. |

The first route—spend—is the most conventional. It does not presume that money guarantees understanding. It merely treats stated priorities as propositions that should have observable budgetary consequences. Because safety research has different compute intensity from training, the metric cannot be a naive compute percentage. A serious accounting system would distinguish researcher headcount, specialized compute, external grants, independent replication, evaluation budgets, security expenditure, and foregone capability work. The laboratory's own proposal that AI developers publish independently checked compute allocations points toward exactly this sort of accountability.

The second—share—need not mean placing the frontier weights on a torrent site. Secure access can be graduated. The laboratory's 2026 embedded-evaluator proposal already recognizes the central principle that outsiders need access similar to internal safety staff, sufficient compute, internal records, and freedom to report findings. The next philosophical step is to treat this not as corporate generosity but as an obligation proportionate to claimed public risk.

The third—slow—is the cleanest test of sincerity because its opportunity cost is visible. If understanding is described as urgently necessary before systems become dramatically more powerful, yet scaling consistently outruns understanding, then eventually one of the two variables must be constrained. An argument that every competitor must slow together is not an argument against slowing; it is an argument for binding coordination rather than unilateral virtue.

The fourth—verify—may be the most intellectually attractive escape. It concedes that one need not possess a complete semantic map of every internal feature to operate a system responsibly. Instead the developer specifies hazards, constructs explicit safety claims, supplies diverse evidence, exposes those claims to independent attack, and accepts residual uncertainty. This is consistent with the emerging safety-case literature and with broader engineering practice. But it requires rhetorical discipline. A safety case supports a bounded proposition under stated assumptions; it does not warrant "trust us because the machine is mysterious."

The fifth—refrain—is the route nobody can claim to believe in unless it is genuinely available. Hans Jonas's ethics of technological responsibility matters precisely because responsibility sometimes means declining an action one has the power and incentive to perform. A safety philosophy that permits every profitable deployment ultimately encounters no sacrifice and therefore offers little evidence about what happens when safety and advantage diverge.

Independent governance belongs across all five routes. The developer should not be sole judge of whether its spending is sufficient, its access adequate, its threshold passed, its safety case persuasive, or its residual risk acceptable. Independent evaluators, public reporting, protected publication rights, conflict-of-interest rules, and a mechanism for resolving access disputes are not accessories to epistemology; they are mechanisms for preventing institutional incentives from silently determining what counts as knowledge. Encouragingly, current proposals from the laboratory being criticized already move in this direction.

That deserves recognition. It also raises the standard against which future conduct should be judged.

## Ignorance without authority

The biologist's fallacy is not that biological thinking has no place in artificial intelligence. Neural metaphors helped create the field; neuroscience-inspired experiments can reveal causal structure; psychology may furnish useful descriptions of complex behavior. The mistake is allowing those metaphors to smuggle the epistemology of natural organisms into artifacts whose computations are, at another level, completely specified.

The monopoly of ignorance is likewise not the mere fact of proprietary technology. Some information genuinely should remain restricted when disclosure materially raises catastrophic risk. The contradiction appears only when a private institution asks the public to regard its own inability to understand a technology as evidence for the institution's special authority over that technology.

Kuhn reminds us that paradigms shape questions. Ryle reminds us that conceptual errors can arise from putting things in the wrong category. Merton and Popper remind us that knowledge improves through organized criticism. Hayek reminds us that expertise is dispersed. Jonas reminds us that expanding technological power enlarges responsibility. Software engineering adds a final, less glamorous lesson: complexity is not conquered by awe but by specification, instrumentation, testing, verification, redundancy, review, and the patient accumulation of evidence.

None of this proves that frontier AI can be made completely intelligible. None proves that unlimited expenditure would solve interpretability. None proves that open weights are always safer. None establishes bad faith on anyone's part.

The argument is instead about burdens.

If a developer says the machine can be adequately understood, it should demonstrate that understanding.

If it says the machine cannot yet be understood, it should spend conspicuously to reduce the gap.

If its own institution cannot solve the problem, it should widen legitimate access to those who might.

If openness is too dangerous, it should accept independent scrutiny under secure conditions.

If mechanistic understanding is unnecessary, it should replace metaphors of mystery with bounded engineering claims and evidence.

And if none of these can make the risk acceptable, it must retain the possibility of not proceeding.

The sacrifices matter because sacrifice distinguishes a constraint from a slogan. A principle that costs nothing when tested against revenue, market position, intellectual property, development speed, or institutional control has not yet demonstrated that it is a governing principle.

The deepest irony of the present debate is therefore not that someone trained to study living systems might see biology in a machine. Cross-disciplinary imagination is often scientifically fertile. It is that the metaphor of scientific humility can, if left unexamined, become a theory of institutional authority: we do not understand the thing; therefore you should trust us to control it.

That inference does not follow.

Ignorance may justify caution. It may justify research. It may justify asking for help. What ignorance cannot, by itself, justify is authority—and the clearest evidence that safety is more than rhetoric is what one is willing to give up for it.

## Notes and references

1. *Tracing the Thoughts of a Large Language Model*, March 27, 2025; primary laboratory research statement describing neuroscience inspiration, an "AI microscope," and "AI biology."
2. *The Adolescence of Technology*, January 2026; primary essay containing the characterization of AI models as "grown rather than built."
3. *The Urgency of Interpretability*, April 2025; primary essay proposing an interpretability "brain scan" and "MRI for AI."
4. *Algorithms for Verifying Deep Neural Networks* and *A Review of Formal Methods Applied to Machine Learning*; surveys of the difficulty and scalability limits of formal neural-network verification.
5. Stanford Encyclopedia of Philosophy, *Gilbert Ryle* and *Category Mistakes*, for Ryle's concept of categorial confusion.
6. Stanford Encyclopedia of Philosophy, *Thomas Kuhn*, on paradigms and disciplinary matrices shaping scientific inquiry.
7. Official organizational history and fellowship biography documenting the unnamed executive's substantial machine-learning leadership as well as earlier scientific formation.
8. *Measurements for Understanding the Pace of AI Development Inside Frontier Labs*; primary source for the one-week 6 percent/12 percent compute measures and their methodological limitations.
9. Stanford Encyclopedia of Philosophy and Routledge Encyclopedia of Philosophy entries on responsibility and culpable ignorance.
10. Hans Jonas, *The Imperative of Responsibility* (English ed. 1984), on technological power and obligations extending toward humanity's future.
11. Robert K. Merton's norms of communalism and organized skepticism; Friedrich Hayek, "The Use of Knowledge in Society"; Karl Popper on criticism and falsifiability.
12. Primary sources documenting open-weight and interpretability releases by several rival frontier developers.
13. *Open Source AI Definition 1.0*, for the distinction between weight access and the fuller information required for open-source AI.
14. Primary sources from rival laboratories acknowledging opacity and pursuing mechanistic interpretability, showing that concern about neural-network opacity is industry-wide rather than unique.
15. *An Update on Independent Evaluators*, October 15, 2026, and *Policy Principles for Embedding Independent Evaluators in Frontier AI Companies*, December 15, 2026, documenting current external-access arrangements and proposed independent-evaluation law.
16. Responsible-scaling and governance materials documenting risk reports, external review, and the independent long-term governance body.
17. E. W. Dijkstra, "On the Reliability of Programs," for the distinction between finding failures through testing and proving their absence.
18. NIST AI Risk Management Framework and AI Security Institute work on safety cases, TEVV, independent review, and the present limits of frontier-AI assurance.
