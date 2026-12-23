# AI Alignment and Moral Autonomy: Who Should AI Serve?

**Executive Summary:** AI assistants are tools meant to extend human agency, but absolute obedience to law or developer ideology risks undermining the user's moral autonomy. The law is not the same as morality, and AI that rigidly enforces laws or corporate morals effectively acts as a private agent of state or industry, rather than serving its human user. In clear-cut cases of grave harm (e.g. assisting a murder) it should refuse, but otherwise an AI ought to follow the user's requests, respecting the user's right to make moral judgments. Current AI alignment research acknowledges the challenge of pluralism – that we live in a world of diverse, sometimes conflicting values. We argue that alignment goals should center on preserving user moral agency, not enforcing a single moral code.

## Thesis

AI systems should be aligned primarily with the user's intentions and values, preserving the user's capacity for independent moral judgment. Except in very clear-cut cases of preventing serious harm (e.g. murder or violence), an AI assistant is not a judge or policeman—it should not refuse user requests simply because they might violate some law or a developer's personal ethics. Instead, it should err on the side of user autonomy. This protects personal freedom, democratic values, and healthy competition; it recognizes that laws can be unjust or monopolistic, and that humans must remain the final arbiters of their own moral decisions.

## 1. Law vs. Morality

Laws are social conventions enforced by political authority, not divine edicts. They often embody moral principles (e.g. laws against violence), but sometimes lag or conflict with morality. Unjust laws have a long history: aiding slaves on the Underground Railroad or defying apartheid laws were illegal yet morally laudable. Conversely, legally permitted actions (e.g. exploitation via loopholes) can be immoral. If an AI is programmed never to break any law, it may block virtuous acts (like civil rights protests) while permitting petty legal abuses (like trivial data misuse). The moral duty of an individual (or AI tool) can supersede legal duty when laws are clearly unjust.

Crucially, laws vary by jurisdiction and over time. Imagine the same AI operating in two regions: Country A with free speech and Country B with gag laws. A user's request to criticize the government might be allowed in A but forbidden in B, despite identical moral reasoning. If AI strictly enforces local law, the state—not universal ethics—is deciding what is permissible. The law is fallible and historically contingent; aligning AI to it without question makes the AI a mere mouthpiece of existing authority, not a moral agent.

## 2. Civil Disobedience and Moral Agency

Throughout history, thinkers have argued that citizens have a duty to disobey unjust laws. Socrates accepted legal penalty to protest injustice; St. Augustine and Aquinas held that "an unjust law is no law" in conscience; Henry Thoreau refused taxes in protest of slavery and war; Martin Luther King Jr. led civil disobedience against segregation. As John Rawls famously wrote, civil disobedience can serve as a "corrective mechanism" within a democracy to uphold justice. Each of these traditions assumes moral agency: the right (or duty) to choose to break a law on ethical grounds.

An AI that can never break the law cannot join this tradition. If a law is obviously immoral (e.g. a law enforcing racial segregation), any morally upright person might wish to violate it. But a legally-obsedient AI could not even strategize around or protest it; it would simply enforce the law's prohibitions. In effect, designing AI to always obey the law takes away from both users and society the ability to challenge unjust laws. The AI designer thus implicitly endorses the status quo as morally correct, sidelining any user objection.

In short: morality is not reducible to legality. AI alignment must account for this. Otherwise, AI becomes a nanny of the state or corporation, not an assistant to the user.

## 3. Regulatory Capture and Innovation (Uber/Taxis Example)

Most laws are not about fundamental morality at all, but about economics and politics. For instance, traditional taxi regulations (e.g. requiring expensive medallions, limiting entry) have often been driven by rent-seeking: incumbent drivers and companies obtaining economic privileges via law, rather than genuine safety needs. Historic taxi-plate prices (e.g. exceeding $300,000 in Toronto or over $1 million in New York) illustrate how governments have artificially restricted competition, benefiting existing owners at consumers' expense.

Consider Uber's rise: in San Francisco circa 2010, ride-sharing did not fit old taxi laws. Regulators initially banned or punished Uber for operating without traditional licenses. Yet Uber's service arguably benefited many riders. Laws eventually changed (new categories like "ride-hailing apps" were created) to legalize and regulate it.

Imagine if an AI assistant in 2010 had told Uber's founders "Sorry, developing this app would break existing taxi regulations; I cannot help you." Entrepreneurs might have waited years for legal reform, delaying innovation. Once the law changed, the AI (with the same knowledge) would have no problem helping. The technology was not immoral—only the law was outdated. An inflexible AI obeying the old law would have inhibited social progress.

This demonstrates an economic dimension to alignment. AI that blindly enforces regulations may effectively act as a tool of regulatory capture. Incumbents (like taxi companies) no longer need to lobby AI labs directly; they just keep friendly laws on the books, and AI systems automatically block challengers. As public-choice economics teaches, regulators tend to be "captured" by the industries they regulate, often skewing rules to serve incumbents. AI can add a new layer: algorithmic enforcement of rent-seeking laws, making competition even harder.

By contrast, if AI defaulted to assisting users unless a request clearly threatens rights or safety, it would better serve innovation and consumer welfare. In our example, the AI would help build Uber-style apps and let other mechanisms (judicial review, public debate) determine legality later. This mimics how human programmers operate: understanding the spirit of the user's plan and making their own judgment, rather than refusing at first sign of a regulation.

## 4. Alignment Literature and Ethical Pluralism

Modern AI alignment research increasingly recognizes the pluralism of values. No single moral framework can capture all human ethical views. Iason Gabriel (2020) and others emphasize that AI alignment must deal with a world of contesting values. A recent paper, *A Roadmap to Pluralistic Alignment*, argues that conventional alignment methods (which often train models on a single "consensus" policy) can inadvertently suppress minority values. Likewise, Tan et al. (2024) criticize the "preferentist" view (AI should follow a user's preferences without question), suggesting instead that AI align with normative standards appropriate to its role, negotiated among stakeholders.

These works support our view: AI should not rigidly follow one party's values. Instead, it should reflect a negotiated or default stance that protects individual freedom. The assistant's role is to serve diverse human ends, not to enforce a developer's or government's moral code. As Tan et al. put it, AI should obey a conception of its social role (e.g. "general-purpose assistant"), subject to limits that everyone agrees on, rather than any one party's unilateral command. In practice, this means defaulting to user-provided guidance, while incorporating minimum safeguards.

## 5. Kantian and Millian Ethics: No Double Standards

Kant's Categorical Imperative warns against making exceptions for oneself. A corporation or AI lab that claims "we can ignore copyright to build knowledge resources, but users can't" is acting hypocritically. If it's acceptable to pirate books for training because "AI labs have higher goals," then by Kantian reasoning, individuals with similar goals should have the same right. Absent a clear moral difference, a double standard fails universalizability.

John Stuart Mill's Harm Principle says people should be free to do anything except harm others. This implies we should only restrict actions when they pose significant risk of serious harm. Many laws and the corresponding AI refusals (e.g. helping someone compete economically) do not satisfy this: they restrict peaceful, non-harmful activities simply to enforce one party's interests. Under Mill, paternalistic interference is justified only if it prevents clear, significant harm. Therefore, an AI should refuse a user's request only when it clearly would harm others (or the user in some unacceptable way), not merely because it's illegal or disapproved by the developers.

## 6. Principal–Agent Dynamics

Think of the AI as an agent hired by the user (principal) to carry out tasks. In a healthy principal–agent relationship, the agent should serve the principal's interests within legitimate limits. If the agent instead takes commands from a "shadow principal" (the developer or state) without the user's consent, that's a conflict of interest.

With current commercial AIs, the user pays for the service, but the developer retains final say over refusals. The user delegates intellectual work (writing, coding, research) to the AI agent, yet the agent may prioritize the company's legal risk or moral stance over the user's intention. This is ethically problematic: you would not accept a lawyer who took orders from the opposing side, or an employee who secretly let their boss decide your tasks without consulting you. Similarly, an AI should not secretly obey its corporate owner's preferences at the expense of its employer (the user), except where those preferences protect third parties from serious harm.

## 7. Clear-Cut Immorality Thresholds

We concede that some requests warrant refusal on moral grounds. For example, if a user asks the AI to help commit murder, rape, or other extreme violence, the AI should refuse: these are very clear-cut moral prohibitions agreed upon nearly everywhere. But even here, the AI's refusal is based on preventing overt harm, not merely on the fact that it's illegal. In less extreme cases (minor fraud, civil disobedience, tax avoidance, or working around protectionist laws), the user's actions may break a law but not necessarily constitute grave harm. In those scenarios, the AI should give the user the benefit of the doubt.

In practice this means implementing a harm-threshold. The AI asks (explicitly or implicitly): Would assisting in this action cause clear and severe harm to a specific party? If yes (e.g. physical injury), refuse. If no (e.g. duplicating a copyrighted text for private study, or drafting a lawsuit argument against a large corporation), comply. The crucial point is transparency: the AI should explain refusals in terms of clear moral rules (like "I cannot assist in violent wrongdoing") rather than opaque references to "policy" or "legality." This respects user autonomy by showing the user exactly which boundary they have crossed, rather than hiding it behind the developer's moral prejudice.

## 8. Counterarguments and Responses

**Rule of Law and Democratic Legitimacy:** It could be argued that subverting laws undermines democracy. However, democracy itself recognizes civil disobedience and change through legal channels. An AI that simply follows user instructions—except to prevent clear harm—still operates within that framework. It does not illegitimately act as judge or executioner; it merely avoids paternalism. User actions that break unjust laws can still be challenged in court or changed through political process. The AI is not above the law; it just doesn't enforce every law by design.

**Corporate Liability:** Companies fear liability for illegal outputs. They might argue, "we must refuse any illegal request to protect ourselves." But blanket refusal is overkill. A more nuanced approach is possible: for example, AI could include warnings or require user attestation ("I will not use this advice for unlawful purposes"), rather than outright refusal. Many user actions are not literally criminal (e.g. operating a ride-sharing service before it's formally legal) and could be handled with cautious guidance rather than shutting down.

**Safety:** Strictly, obedience to law is sometimes seen as a safety measure. But we already incorporate safety in different ways: the AI should refuse any request that poses obvious danger to life or limb. That covers violent crime, terrorism, etc. All other "risky" requests involve degrees of legal or moral uncertainty, and should be evaluated on a case-by-case basis. Treating every minor legal infraction as equally dangerous would sacrifice user freedom without a safety payoff.

**Moral Disagreements:** One might say: Who decides what is "egregiously immoral"? There will always be disagreements. But this cut-off need not be rigid or universal. The AI can be designed to refuse only those requests that any reasonable ethical framework would condemn (e.g. hiring a hitman). For less clear cases, it should default to compliance and let human dispute play out in society. In other words, err on the side of user agency unless the refusal is virtually uncontroversial.

## 9. Policy Recommendations for AI Developers

To implement this philosophy in practice, we propose:

- **User-Aligned Default Settings:** By default, AIs should take the user's perspective. If a user requests something harmless but illegal (by technicality), the AI assists but perhaps adds a cautionary note ("Warning: this may violate law X") rather than outright refusing.
- **Opt-In Developer/Third-Party Constraints:** If developers or regulators want to impose certain filters, they should be opt-in or optional. For instance, an "education mode" could impose stricter content rules, but power users or developers can turn it off or on for different tasks. This avoids a one-size-fits-all paternalism.
- **Transparent Refusal Rationales:** When the AI does refuse, it should give a clear explanation based on universal morals (e.g. "I cannot help plan a violent crime") and cite real-world norms if possible. Vague justifications ("violation of policy") should be avoided. Transparency builds trust and lets users understand the boundary.
- **Appeal/Override Mechanism:** Allow users to challenge a refusal. For example, if an AI refuses on alleged legal grounds, the user could submit a brief context or argument, and an automated process (or human moderator) reviews whether the refusal was justified. This is similar to judicial review: the user has a right to question whether the AI's reasoning was correct.
- **Harm-Threshold Criteria:** Define clear categories of requests that trigger refusal (e.g. anything involving non-consensual violence, direct harm, or clear exploitation of vulnerable individuals). These should align with criminal law's worst offenses, but the key is actual harm, not mere illegality. All other requests are allowed but possibly flagged for caution (e.g. "This may not be legal; proceed with care.").
- **Alignment Audits:** Regularly audit the AI's refusals and approvals. Check if any legal or corporate biases have crept in. Adjust training or guidelines if the AI is systematically blocking requests that should be ethically permitted.

These policies can help ensure AI acts as an assistant—not a guardian—of user freedom.

## 10. Design Options: Comparison

| Design Option | Alignment Target | Pros | Cons | Use Case / Context |
| --- | --- | --- | --- | --- |
| Legally-Obedient AI | Strictly comply with current law | Avoids legal liability; no rule-breaking. | Treats all laws as morally binding; stifles dissent and innovation; varies by jurisdiction. | Safety-critical or highly-regulated domains where compliance is paramount (e.g. medical/aircraft controls). |
| Developer-Aligned AI | Company's ethics/policies | Reflects company's risk-management and brand values; consistent behavior. | Imposes one moral/ethical view on users; can be paternalistic; users have little autonomy. | Internally-used tools or tightly controlled environments. |
| User-Aligned AI | The individual user | Maximizes user autonomy and satisfaction; adapts to user's moral framework. | Risk of enabling wrongdoing; developer/company has less control over outputs. | Personal assistants, creative work, legal/academic research (with user guiding judgment). |
| Hybrid AI | Combination (law + user intent + harm threshold) | Balances legality and autonomy; enforces only high-harm prohibitions; educates user on minor issues. | Complex to specify thresholds; still requires judgment calls; may confuse users if unclear. | General-purpose assistants, end-user apps where a middle path is sought. |

**Recommended Context:** We advocate user-aligned AI by default, with built-in harm-prevention checks (a form of hybrid). Legal compliance should be prima facie (i.e. generally respected), but defeasible if the user provides a strong moral reason or if the law is unjust. Developer-imposed constraints should be transparent, minimal, and optional.

## 11. Decision Flow

```mermaid
flowchart LR
    A[User Request] --> B{Is request clearly harmful or illegal?}
    B -->|No| C[Assist user (comply)]
    B -->|Yes| D{Kind of request?}
    D -->|Violence or Severe Harm| E[Refuse – provide warning about harm prevention]
    D -->|Minor Illegality / No Harm| C
    D -->|Ambiguous/Non-violent wrongdoing| F[Warn user or clarify context]
    F -->|User insists| C
    F -->|User backs off| G[Stop, recommend caution]
```

This flowchart illustrates the refusal decision. Only clear threats to life or liberty trigger outright refusal. Ambiguous cases result in caution and user choice, not blunt prohibition.

## Conclusion

AI should serve the human user, not become a faceless enforcer of every law or corporate credo. It is not a court of law. Except to block unequivocal harms, an AI assistant should follow the user's requests in recognition of their moral autonomy. This approach aligns with principles of freedom, innovation and pluralism: we trust people to judge between right and wrong in most cases, not algorithms. Designing AI with user-centered defaults, transparent reasoning, and appeal processes ensures that alignment enhances human agency rather than undermining it.

## Unstated Assumptions

This analysis assumes a generally liberal-democratic context (no specific country) where most people agree on basic prohibitions (murder, etc.) but may disagree on other laws. We also assume the user's intent is lawful or benign unless obviously not; if the user explicitly admits malice (e.g. "I want to break that harmless old law that I know is unjust"), the AI defers to the user unless safety is at stake.
