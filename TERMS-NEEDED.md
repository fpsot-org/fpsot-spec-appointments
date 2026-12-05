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
14. **non-transferable → « incessible »** (a booking that only its subject may use). It is the legal adjective for a right that cannot be assigned; *non transférable* is the plainer candidate. To confirm.
15. **hoarding → « accaparement »** (booking slots to hold or resell them). To confirm.
16. **buffer → « marge »** (busy time of the resources before or after a slot). *Temps tampon* is another candidate. To confirm.
17. **minimum notice → « préavis minimal »** (how long before the start a booking must be made). To confirm.
18. **anti-starvation rule → « règle contre l'attente indéfinie »**. A descriptive phrase; *règle anti-famine* copies the computing term and reads oddly in French. To confirm.
19. **keyed pseudonym → « pseudonyme à clé »**, after the observability specification (OBS-093). To confirm against its French text.
20. **pre-application → « prédemande »**, the form of the French passport service (*pré-demande* on ANTS pages). The pages write it without a hyphen, after the rectified spelling.
21. **reversal of a no-show → « levée de la non-présentation »**, verb « lever la non-présentation ». The draft said « annuler / annulation », which collides with « annulation » for a cancellation. *Révocation* is the other candidate.
22. **public name → « nom public »** of a service point, the neutral name that reminders, calendar files and displays use. To confirm.
23. **business event → « événement d'affaires »** and **process mining → « exploration de processus »**, aligned with the French text of the observability specification.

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
    en: {full: "no-show policy", definition: "The data of a profile that a consequence of a no-show needs from the law: its consequence, its legal basis, its cancellation window and the misses that it counts."}
    fr: {full: "politique de non-présentation", definition: "Données d’un profil dont a besoin une conséquence d’une non-présentation selon la loi : sa conséquence, son fondement juridique, son délai d’annulation et les absences qu’elle compte."}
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
  - id: public-name
    kind: term
    en: {full: "public name", definition: "The neutral name of a service point, which names no program, and which reminders, calendar exports and public displays use."}
    fr: {full: "nom public", definition: "Nom neutre d’un point de service, qui ne nomme aucun programme, et qu’emploient les rappels, les exportations de calendrier et les affichages publics."}
    source: {name: "FPSOT appointments specification, APT-020; French form to confirm, see decision 22", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: check-in-rule
    kind: term
    en: {full: "check-in rule", definition: "A rule that a service type declares, with a code, a version and a condition in plain language, which may record an outcome without staff."}
    fr: {full: "règle d’enregistrement", definition: "Règle que déclare un type de service, avec un code, une version et une condition en langage clair, qui peut consigner un résultat sans le personnel."}
    source: {name: "FPSOT appointments specification, APT-041; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: excuse-deadline
    kind: term
    en: {full: "excuse deadline", definition: "The local date of a no-show plus the excuse period of the service type, until which the person may give a reason."}
    fr: {full: "échéance d’excuse", definition: "Date locale d’une non-présentation plus le délai d’excuse du type de service, jusqu’à laquelle la personne peut donner une raison."}
    source: {name: "FPSOT appointments specification, APT-045; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: no-show-reversal
    kind: term
    en: {full: "reversal of a no-show", definition: "The act by which staff replace a recorded no-show with another outcome, with a reason, which withdraws each consequence."}
    fr: {full: "levée de la non-présentation", definition: "Acte par lequel le personnel remplace une non-présentation consignée par un autre résultat, avec un motif, ce qui retire chaque conséquence."}
    source: {name: "FPSOT appointments specification, APT-042; French form proposed, see decision 21", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: manage-page
    kind: term
    en: {full: "manage page", definition: "A page on a domain of the body, with no secret in its address, that asks for the reference with a second factor, or a sign-in, before it opens a booking."}
    fr: {full: "page de gestion", definition: "Page sur un domaine de l’organisme, sans secret dans son adresse, qui demande le numéro avec un second facteur, ou une connexion, avant d’ouvrir un rendez-vous."}
    source: {name: "FPSOT appointments specification, APT-073 and APT-074; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: group-slot
    kind: term
    en: {full: "group slot", definition: "A time slot whose capacity holds several bookings, and which counts once against each of its resources."}
    fr: {full: "plage horaire de groupe", definition: "Plage horaire dont la capacité contient plusieurs rendez-vous, et qui compte une seule fois pour chacune de ses ressources."}
    source: {name: "FPSOT appointments specification, APT-032; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: non-transferable
    kind: term
    en: {full: "non-transferable", definition: "Said of a booking that keeps its subject across its replacements, and that only its subject, a representative on record or staff may book, change or cancel."}
    fr: {full: "incessible", definition: "Se dit d’un rendez-vous qui garde sa personne visée dans ses remplacements, et que seuls sa personne visée, un représentant au dossier ou le personnel peuvent réserver, modifier ou annuler."}
    source: {name: "FPSOT appointments specification, APT-096; French form to confirm, see decision 14", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: hoarding
    kind: term
    en: {full: "hoarding", definition: "Booking more slots than one needs, to hold them or to resell them."}
    fr: {full: "accaparement", definition: "Fait de réserver plus de plages horaires qu’il n’en faut, pour les garder ou les revendre."}
    source: {name: "FPSOT appointments specification, APT-096 and APT-097; French form to confirm, see decision 15", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: buffer
    kind: term
    en: {full: "buffer", definition: "Busy time of the resources before or after a slot, which no booking takes."}
    fr: {full: "marge", definition: "Temps occupé des ressources avant ou après une plage horaire, qu’aucun rendez-vous ne prend."}
    source: {name: "FPSOT appointments specification, APT-022; French form to confirm, see decision 16", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: minimum-notice
    kind: term
    en: {full: "minimum notice", definition: "How long before the start of a slot a person must book it."}
    fr: {full: "préavis minimal", definition: "Temps avant le début d’une plage horaire où une personne doit au plus tard la réserver."}
    source: {name: "FPSOT appointments specification, APT-022; French form to confirm, see decision 17", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: anti-starvation-rule
    kind: term
    en: {full: "anti-starvation rule", definition: "The rule of a queue by which, after a stated count of calls out of arrival order, the next call takes the longest wait."}
    fr: {full: "règle contre l’attente indéfinie", definition: "Règle d’une file d’attente selon laquelle, après un nombre déclaré d’appels hors de l’ordre d’arrivée, l’appel suivant prend l’attente la plus longue."}
    source: {name: "FPSOT appointments specification, APT-054; French form to confirm, see decision 18", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: keyed-pseudonym
    kind: term
    en: {full: "keyed pseudonym", definition: "A value that a keyed hash derives from an account or a key, which lets a service count without knowing who the person is."}
    fr: {full: "pseudonyme à clé", definition: "Valeur qu’un hachage à clé tire d’un compte ou d’une clé, et qui permet à un service de compter sans savoir qui est la personne."}
    source: {name: "FPSOT observability specification, OBS-093; FPSOT appointments specification, APT-061 and APT-063; see decision 19", url: "https://github.com/fpsot-org/fpsot-spec-appointments", checked: "2026-12-05"}
  - id: pre-application
    kind: term
    en: {full: "pre-application", definition: "An application that a person starts online before an appointment, whose number keys that appointment."}
    fr: {full: "prédemande", definition: "Demande qu’une personne commence en ligne avant un rendez-vous, et dont le numéro sert de clé à ce rendez-vous."}
    source: {name: "Agence nationale des titres sécurisés, coordination interface; see decision 20", url: "https://api-coordination.rendezvouspasseport.ants.gouv.fr/docs", checked: "2026-11-28"}
```
