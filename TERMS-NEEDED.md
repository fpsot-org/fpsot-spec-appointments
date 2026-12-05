# Terms needed

Entries in the format of `termbase/terms.yaml` of fpsot-spec-writing, for a pull request to the term base.
The pages of this specification write these terms in plain text for now, and will use the term attributes once the term base has them.
The research could not query TERMIUM Plus, which refused every request. French forms marked "to confirm" have no record that the writer could check in the Grand dictionnaire terminologique (GDT) of the Office québécois de la langue française.
French forms that come from a GDT record or a French text that the research read say so in their source.
The term base already holds *reference number*, *service standard*, *retention class*, *jurisdiction profile*, *acting party* and *conformance class*, which these pages reuse.

## Decisions for the lead (provisional French forms)

1. **appointment, booking → « rendez-vous »** (GDT 8352709). The English pages say "booking" for the record and "appointment" for the meeting; the French pages say « rendez-vous » for both, and « réservation » or « prise de rendez-vous » only for the act of booking. The plan's title « Spécification FPSOT sur les rendez-vous » follows this.
2. **time slot, slot → « plage horaire »** (GDT 26502746, which also accepts *tranche horaire* and *bloc horaire*). French texts of France use *créneau*; the French pages never do.
3. **no-show → « non-présentation »**. The GDT record 8417745 prefers *défaillance* and accepts *non-présentation* and *défection*; French official texts say *rendez-vous non honoré*. The plan asked for « non-présentation », which reads plainly; the lead may prefer *défaillance*. A no-show fee is then « frais de non-présentation » (GDT 18985197 gives *frais de défection*, air transport).
4. **walk-in → « sans rendez-vous »** (eServiceCanada; GDT 8870350). A walk-in visit is « une visite sans rendez-vous ».
5. **ticket → « billet »** (GDT 8416009 prefers *billet*, accepts *ticket*). Common usage at counters says « numéro ».
6. **check-in → « enregistrement »** (eServiceCanada French: *vous enregistrer auprès d'un employé*). The GDT record of *enregistrement* is from air transport; *inscription* (GDT 26501410) is another candidate.
7. **virtual waiting room → « salle d'attente virtuelle »**, and **pre-queue → « préfile »**. No GDT record exists for either; *préfile* is a coinage to confirm.
8. **hold → « retenue »** of a time slot. To confirm; *réservation provisoire* is another candidate.
9. **outcome window → « fenêtre de résultat »** and **grace period → « délai de grâce »**. To confirm.
10. **manage link → « lien de gestion »**, **calendar export → « exportation de calendrier »**. To confirm.
11. **adjustment → « accommodement »**, after *accommodement raisonnable* of the Québec disability policy. The English pages say "adjustment" for a coded need, such as an interpreter, after the cross-government appointment pattern of the United Kingdom.
12. **Spelling of our codes.** English prose is US spelling ("canceled"), but the state codes keep `cancelled-by-person` and `cancelled-by-body`, after the plan and the `cancelled` value of the applications model, and iCalendar writes `CANCELLED`. The lead may prefer `canceled-*` codes before the first release; changing them later would be a breaking change.
13. **Notification class.** The model names its class `AppointmentNotification`, since the imported applications model already holds a class named `Notification`.

```yaml
  - id: appointment
    kind: term
    en: {full: "appointment", definition: "A time and a place, or a channel, at which a public body agrees to serve one person for one service."}
    fr: {full: "rendez-vous", definition: "Moment et lieu, ou canal, auxquels un organisme public convient de servir une personne pour un service."}
    source: {name: "Grand dictionnaire terminologique, fiche 8352709", url: "https://vitrinelinguistique.oqlf.gouv.qc.ca/fiche-gdt/fiche/8352709", checked: "2026-11-28"}
  - id: booking
    kind: term
    en: {full: "booking", definition: "The record of one appointment, from the hold or the booking to its outcome, with its reference, its time, its zone and its states."}
    fr: {full: "rendez-vous", definition: "Donnée d’un rendez-vous, de la retenue ou de la réservation jusqu’à son résultat, avec son numéro, son heure, son fuseau et ses états."}
    source: {name: "FPSOT appointments specification, APT-035; French form provisional, see decision 1", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: service-point
    kind: term
    en: {full: "service point", definition: "A place or a virtual channel where a public body serves people, with its own address or link, its accessibility and its time zone."}
    fr: {full: "point de service", definition: "Lieu ou canal virtuel où un organisme public sert les personnes, avec sa propre adresse ou son lien, son accessibilité et son fuseau horaire."}
    source: {name: "FPSOT appointments specification, APT-020; French form to confirm (centre de services is the usage of some bodies)", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: service-type
    kind: term
    en: {full: "service type", definition: "What a person can book, declared as data: its duration, its resources, its cut-offs, its rules and the personal data that it collects."}
    fr: {full: "type de service", definition: "Ce qu’une personne peut réserver, déclaré en données : sa durée, ses ressources, ses heures limites, ses règles et les renseignements personnels qu’il recueille."}
    source: {name: "FPSOT appointments specification, APT-022; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: time-slot
    kind: term
    en: {full: "time slot", definition: "A span of time of the resources of one service type that a person can hold or book, stored with its local time, its zone and its instant."}
    fr: {full: "plage horaire", definition: "Période des ressources d’un type de service qu’une personne peut retenir ou réserver, gardée avec son heure locale, son fuseau et son instant."}
    source: {name: "Grand dictionnaire terminologique, fiche 26502746", url: "https://vitrinelinguistique.oqlf.gouv.qc.ca/fiche-gdt/fiche/26502746", checked: "2026-11-28"}
  - id: hold
    kind: term
    en: {full: "hold", definition: "A short reservation of a time slot while a person books, with a declared duration, which ends on expiry, cancellation or abandonment."}
    fr: {full: "retenue", definition: "Réservation brève d’une plage horaire pendant qu’une personne réserve, d’une durée déclarée, qui prend fin à l’expiration, à l’annulation ou à l’abandon."}
    source: {name: "FPSOT appointments specification, APT-031; French form to confirm, see decision 8", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: grace-period
    kind: term
    en: {full: "grace period", definition: "How long after the start of an appointment a late person still counts as arrived, before anyone may record a no-show."}
    fr: {full: "délai de grâce", definition: "Temps après le début d’un rendez-vous pendant lequel une personne en retard compte encore comme arrivée, avant que quiconque puisse consigner une non-présentation."}
    source: {name: "FPSOT appointments specification, APT-041; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: no-show
    kind: term
    en: {full: "no-show", definition: "The fact that a person did not come to a booked appointment, which a person or a declared rule records after the grace period."}
    fr: {full: "non-présentation", definition: "Fait qu’une personne ne s’est pas présentée à un rendez-vous, que consigne une personne ou une règle déclarée après le délai de grâce."}
    source: {name: "Grand dictionnaire terminologique, fiche 8417745 (défaillance preferred; non-présentation accepted); see decision 3", url: "https://vitrinelinguistique.oqlf.gouv.qc.ca/fiche-gdt/fiche/8417745", checked: "2026-11-28"}
  - id: no-show-policy
    kind: term
    en: {full: "no-show policy", definition: "The data that a consequence of a no-show needs: its legal basis, its cancellation window, its excuse path and its notice."}
    fr: {full: "politique de non-présentation", definition: "Données dont a besoin une conséquence d’une non-présentation : son fondement juridique, son délai d’annulation, sa voie d’excuse et son avis."}
    source: {name: "FPSOT appointments specification, APT-043; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: walk-in
    kind: term
    en: {full: "walk-in", definition: "A visit to a service point without an appointment, which a queue serves."}
    fr: {full: "sans rendez-vous", definition: "Visite à un point de service sans rendez-vous, que sert une file d’attente."}
    source: {name: "Grand dictionnaire terminologique, fiche 8870350; eServiceCanada, French version", url: "https://vitrinelinguistique.oqlf.gouv.qc.ca/fiche-gdt/fiche/8870350", checked: "2026-11-28"}
  - id: queue
    kind: term
    en: {full: "queue", definition: "The ordered set of tickets of one service point that staff call, with its priority classes and its rules of order."}
    fr: {full: "file d’attente", definition: "Ensemble ordonné des billets d’un point de service que le personnel appelle, avec ses catégories prioritaires et ses règles d’ordre."}
    source: {name: "Grand dictionnaire terminologique, fiche 17484992", url: "https://vitrinelinguistique.oqlf.gouv.qc.ca/fiche-gdt/fiche/17484992", checked: "2026-11-28"}
  - id: ticket
    kind: term
    en: {full: "ticket", definition: "The code of a walk-in or check-in visit in a queue: a queue code and three digits, which holds no personal data."}
    fr: {full: "billet", definition: "Code d’une visite sans rendez-vous ou enregistrée dans une file d’attente : un code de file et trois chiffres, sans renseignement personnel."}
    source: {name: "Grand dictionnaire terminologique, fiche 8416009 (billet preferred, ticket accepted); see decision 5", url: "https://vitrinelinguistique.oqlf.gouv.qc.ca/fiche-gdt/fiche/8416009/ticket", checked: "2026-11-28"}
  - id: check-in
    kind: term
    en: {full: "check-in", definition: "The record that a person arrived for a booked appointment, with its instant, its method and the acting party."}
    fr: {full: "enregistrement", definition: "Donnée qui atteste qu’une personne est arrivée à un rendez-vous, avec son instant, sa méthode et la partie qui agit."}
    source: {name: "eServiceCanada, French version; French form to confirm, see decision 6", url: "https://eservices.canada.ca/fr/reservation/", checked: "2026-11-28"}
  - id: waitlist
    kind: term
    en: {full: "waitlist", definition: "A list of people who asked for an earlier slot, which sends a capped number of offers and never moves a booking on its own."}
    fr: {full: "liste d’attente", definition: "Liste des personnes qui ont demandé une plage horaire plus tôt, qui envoie un nombre limité d’offres et ne déplace jamais un rendez-vous d’elle-même."}
    source: {name: "Grand dictionnaire terminologique, fiche 17042264", url: "https://vitrinelinguistique.oqlf.gouv.qc.ca/fiche-gdt/fiche/17042264", checked: "2026-11-28"}
  - id: virtual-waiting-room
    kind: term
    en: {full: "virtual waiting room", definition: "A service in front of a release of slots that admits people in a published order at a declared rate, with signed tokens."}
    fr: {full: "salle d’attente virtuelle", definition: "Service placé devant une ouverture de plages horaires, qui admet les personnes dans un ordre publié, selon un débit déclaré, avec des jetons signés."}
    source: {name: "FPSOT appointments specification, APT-060; French form to confirm, see decision 7", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: pre-queue
    kind: term
    en: {full: "pre-queue", definition: "The people who wait in a virtual waiting room before a scheduled opening, who get a random order at the opening."}
    fr: {full: "préfile", definition: "Personnes qui attendent dans une salle d’attente virtuelle avant une ouverture planifiée, et qui reçoivent un ordre aléatoire à l’heure d’ouverture."}
    source: {name: "FPSOT appointments specification, APT-061; French form coined, to confirm", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: admission-token
    kind: term
    en: {full: "admission token", definition: "A signed, expiring token that a virtual waiting room gives to admit one booking session, with no personal data."}
    fr: {full: "jeton d’admission", definition: "Jeton signé et à durée limitée qu’une salle d’attente virtuelle remet pour admettre une session de réservation, sans renseignement personnel."}
    source: {name: "FPSOT appointments specification, APT-063; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: fairness-rule
    kind: term
    en: {full: "fairness rule", definition: "The published rule of a scheduled release: its opening, its pre-queue, how the order is drawn, its admission rate and its lifetimes."}
    fr: {full: "règle d’équité", definition: "Règle publiée d’une ouverture planifiée : son heure, sa préfile, la façon de tirer l’ordre, son débit d’admission et ses durées de validité."}
    source: {name: "FPSOT appointments specification, APT-060; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: manage-link
    kind: term
    en: {full: "manage link", definition: "A link on a domain of the body that opens one booking only, to change or cancel it, and that expires."}
    fr: {full: "lien de gestion", definition: "Lien sur un domaine de l’organisme qui n’ouvre qu’un seul rendez-vous, pour le modifier ou l’annuler, et qui expire."}
    source: {name: "FPSOT appointments specification, APT-073; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: calendar-export
    kind: term
    en: {full: "calendar export", definition: "An iCalendar file of one booking, with a stable UID and a SEQUENCE that grows with each change."}
    fr: {full: "exportation de calendrier", definition: "Fichier iCalendar d’un rendez-vous, avec un UID stable et une SEQUENCE qui croît à chaque modification."}
    source: {name: "FPSOT appointments specification, APT-074; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: adjustment
    kind: term
    en: {full: "adjustment", definition: "A coded need of a person for an appointment, such as an interpreter or a step-free room, that the booking takes as a resource."}
    fr: {full: "accommodement", definition: "Besoin codé d’une personne pour un rendez-vous, comme un interprète ou une salle sans marche, que le rendez-vous prend comme ressource."}
    source: {name: "Politique L'accès aux documents et aux services offerts au public pour les personnes handicapées (accommodement raisonnable); French form to confirm, see decision 11", url: "https://www.quebec.ca/gouvernement/ministeres-organismes/office-personnes-handicapees/publications/mise-en-oeuvre-politique-acces-documents-services", checked: "2026-11-28"}
```
